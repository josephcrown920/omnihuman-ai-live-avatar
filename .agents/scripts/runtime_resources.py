from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from dataclasses import asdict
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from validate_workspace import Finding, read_inventory

PROVENANCE_PATH = ".agents/catalog/source-runtime.json"


def relative_path(root: Path, value: str) -> Path:
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ValueError(f"Invalid repository-relative path: {value}")
    target = root / path
    if not target.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Resource escapes repository: {value}")
    return target


def load_provenance(root: Path) -> dict[str, Any]:
    report = json.loads(relative_path(root, PROVENANCE_PATH).read_text())
    if not isinstance(report, dict) or report.get("schema_version") != 1:
        raise ValueError("Expected source-runtime provenance version 1")
    repository = report["source_repository"]
    if not isinstance(repository, str):
        raise TypeError("Source repository URL must be a string")
    source = urlparse(repository)
    if source.scheme != "https" or not source.hostname or source.username or source.password:
        raise ValueError("Source must be a public HTTPS repository URL without credentials")
    if source.query or source.fragment:
        raise ValueError("Source repository URL must not contain query or fragment data")
    if not re.fullmatch(r"[0-9a-f]{40}", report["source_revision"]):
        raise ValueError("Source revision must be an immutable Git revision")
    files = report["files"]
    if not isinstance(files, dict) or not files:
        raise ValueError("Source file inventory must be a nonempty mapping")
    for relative, record in files.items():
        if not isinstance(record, dict):
            raise TypeError(f"Invalid source record: {relative}")
        if not re.fullmatch(r"[0-9a-f]{64}", record["source_sha256"]):
            raise ValueError(f"Invalid source hash: {relative}")
        source_path = Path(record["source_path"])
        if source_path.is_absolute() or ".." in source_path.parts or not source_path.parts:
            raise ValueError(f"Invalid source path: {relative}")
    aliases = report["aliases"]
    if not isinstance(aliases, dict) or not all(
        isinstance(key, str) and isinstance(value, str) for key, value in aliases.items()
    ):
        raise ValueError("Aliases must map relative paths to relative directory targets")
    preserved = report["preserve_bytes"]
    if not isinstance(preserved, list) or any(
        not isinstance(name, str) or name not in files for name in preserved
    ):
        raise ValueError("Every preserved file must have recorded source provenance")
    local = report.get("local_resources", [])
    if not isinstance(local, list) or not all(isinstance(name, str) for name in local):
        raise ValueError("Local resources must be repository-relative path strings")
    return report


def validate_runtime_resources(root: Path, portable_files: set[str]) -> list[Finding]:
    try:
        report = load_provenance(root)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as error:
        return [Finding("runtime.provenance", PROVENANCE_PATH, str(error))]
    findings = []
    for relative in [PROVENANCE_PATH, *report["files"], *report.get("local_resources", [])]:
        try:
            path = relative_path(root, relative)
        except (ValueError, RuntimeError) as error:
            findings.append(Finding("runtime.contained", relative, str(error)))
            continue
        if relative not in portable_files:
            findings.append(Finding("runtime.portable", relative, "Resource absent from inventory"))
        if not path.is_file():
            findings.append(Finding("runtime.exists", relative, "Required runtime resource missing"))
        elif relative in report["preserve_bytes"]:
            try:
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
            except OSError as error:
                findings.append(Finding("runtime.readable", relative, str(error)))
                continue
            if digest != report["files"][relative]["source_sha256"]:
                findings.append(Finding(
                    "runtime.compatibility_hash", relative,
                    "Compatibility resource differs from committed source bytes",
                ))
    for relative, target in report["aliases"].items():
        try:
            path = relative_path(root, relative)
            valid = (
                not Path(target).is_absolute()
                and path.is_symlink()
                and path.readlink() == Path(target)
                and path.is_dir()
            )
        except (OSError, ValueError, RuntimeError):
            valid = False
        if not valid:
            findings.append(Finding("runtime.alias", relative, "Expected relative directory alias"))
        if relative not in portable_files:
            findings.append(Finding("runtime.portable", relative, "Alias absent from inventory"))
    if "rule_contract_sha256" in report:
        relative = ".agents/contracts/rules.json"
        try:
            rules = json.loads(relative_path(root, relative).read_text())["rules"]
            semantics = [
                {key: value for key, value in rule.items() if key != "owner_path"}
                for rule in rules
            ]
            digest = hashlib.sha256(
                json.dumps(semantics, sort_keys=True, separators=(",", ":")).encode()
            ).hexdigest()
            if digest != report["rule_contract_sha256"]:
                raise ValueError("Shared rule definitions differ from source")
            for rule in rules:
                owner = relative_path(root, rule["owner_path"])
                if not owner.is_file() or rule["owner_path"] not in portable_files:
                    raise ValueError(f"Missing or untracked rule owner: {rule['owner_path']}")
        except (OSError, ValueError, KeyError, TypeError, AttributeError, RuntimeError) as error:
            findings.append(Finding("runtime.rule_contract", relative, str(error)))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Check extracted runtime resource closure read-only")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--inventory", type=Path, help="Prospective portable file inventory")
    args = parser.parse_args()
    try:
        root = args.root.resolve()
        findings = validate_runtime_resources(root, read_inventory(root, args.inventory))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        findings = [Finding("runtime.inventory", PROVENANCE_PATH, str(error))]
    print(json.dumps({"ok": not findings, "findings": [asdict(item) for item in findings]}, indent=2))
    return int(bool(findings))


if __name__ == "__main__":
    raise SystemExit(main())
