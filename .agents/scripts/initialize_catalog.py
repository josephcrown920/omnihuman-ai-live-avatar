from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
from pathlib import Path

from sync_catalog import write_atomic
from validate_workspace import bundle_hashes, validate_skill

PARENT_SKILLS = {
    "ai-live-avatar", "live-avatar-dialogue", "seedream-avatar-portrait",
    "omnihuman-prompt", "avatar-audio-conform", "seedream-prompt", "seed-audio-prompt",
}


def initial_outputs(root: Path) -> dict[Path, str]:
    catalog_path = root / ".agents/catalog/skills.json"
    lock_path = root / "skills-lock.json"
    integrity_path = root / ".agents/catalog/integrity.json"
    for path in (catalog_path, lock_path, integrity_path):
        if path.exists() or path.is_symlink():
            raise ValueError(f"{path.name} already exists; use reviewed sync_catalog updates")
    report = json.loads((root / ".agents/catalog/source-runtime.json").read_text())
    copied = {
        Path(relative).parent.name
        for relative in report["files"]
        if relative.startswith(".agents/skills/") and relative.endswith("/SKILL.md")
    }
    skills = {path.parent.name: path for path in (root / ".agents/skills").glob("*/SKILL.md")}
    expected = copied | PARENT_SKILLS
    if set(skills) != expected:
        raise ValueError(
            f"Skill readiness mismatch: missing={sorted(expected - set(skills))}, "
            f"unexpected={sorted(set(skills) - expected)}"
        )
    readme = (root / "README.md").read_text()
    upstream = report["upstream_metadata"]
    source_catalog = upstream[".agents/catalog/skills.json"]["skills"]
    source_lock = upstream["skills-lock.json"]["skills"]
    catalog, lock = {}, {}
    for name, skill in sorted(skills.items()):
        metadata, findings = validate_skill(skill)
        if findings:
            raise ValueError("; ".join(item.message for item in findings))
        rows = re.findall(
            r"^\| \*\*" + re.escape(name) + r"\*\* \| (.*?) \|$", readme, re.MULTILINE
        )
        if len(rows) != 1 or not rows[0].strip():
            raise ValueError(f"{name}: expected one nonempty README skill row")
        entry = copy.deepcopy(source_catalog.get(name, {})) if name in copied else {}
        entry.update(
            kind=entry.get("kind", "orchestrator" if name == "ai-live-avatar" else "leaf"),
            description=metadata["description"].strip(),
            readme_summary=rows[0],
            dependencies=entry.get("dependencies", []),
        )
        entry.setdefault("source_revision", "workspace")
        entry.setdefault("upstream_hash", None)
        entry["extraction_notes"] = (
            "Copied support bundle with reviewed avatar overlays; see source-runtime.json "
            "for committed source bytes, original metadata and adaptations."
            if name in copied else "Locally authored or adapted avatar workspace skill."
        )
        catalog[name] = entry
        record = copy.deepcopy(source_lock.get(name, {})) if name in copied else {}
        record.setdefault("source", "./local")
        record.setdefault("sourceType", "local")
        if record["sourceType"] == "local":
            record["skillPath"] = str(skill.relative_to(root))
            record["computedHash"] = hashlib.sha256(skill.read_bytes()).hexdigest()
        lock[name] = record
    return {
        catalog_path: json.dumps({"schema_version": 1, "skills": catalog}, indent=2) + "\n",
        lock_path: json.dumps({"version": 1, "skills": lock}, indent=2) + "\n",
        integrity_path: json.dumps({
            "schema_version": 1, "algorithm": "sha256", "files": bundle_hashes(root),
        }, indent=2) + "\n",
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Initialize catalog once after avatar skills and README rows are ready"
    )
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        root = args.root.resolve()
        outputs = initial_outputs(root)
        if args.write:
            for path, content in outputs.items():
                write_atomic(path, content, overwrite=False)
        print(json.dumps({
            "mode": "write" if args.write else "preview",
            "outputs": [str(path.relative_to(root)) for path in outputs],
        }, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({"error": str(error)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
