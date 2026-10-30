from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/scripts"))

from runtime_resources import validate_runtime_resources


class RuntimeResourceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.relative = ".agents/skills/example/assets/template.html"
        self.resource = self.root / self.relative
        self.resource.parent.mkdir(parents=True)
        self.resource.write_text("<html></html>")
        self.report_path = self.root / ".agents/catalog/source-runtime.json"
        self.report_path.parent.mkdir(parents=True)
        self.report = {
            "schema_version": 1,
            "source_repository": "https://github.com/example/runtime",
            "source_revision": "a" * 40,
            "files": {
                self.relative: {
                    "source_path": self.relative,
                    "source_sha256": hashlib.sha256(self.resource.read_bytes()).hexdigest(),
                },
            },
            "aliases": {".trae/skills": "../.agents/skills"},
            "preserve_bytes": [self.relative],
        }
        (self.root / ".trae").mkdir()
        (self.root / ".trae/skills").symlink_to("../.agents/skills")
        self.inventory = {self.relative, ".trae/skills", ".agents/catalog/source-runtime.json"}
        self.save()

    def save(self):
        self.report_path.write_text(json.dumps(self.report))

    def codes(self):
        return {item.rule_id for item in validate_runtime_resources(self.root, self.inventory)}

    def test_closed_resources_and_relative_alias_pass(self):
        self.assertEqual(self.codes(), set())

    def test_missing_and_untracked_resources_fail_independently(self):
        self.inventory.remove(self.relative)
        self.assertIn("runtime.portable", self.codes())
        self.inventory.add(self.relative)
        self.resource.unlink()
        self.assertIn("runtime.exists", self.codes())

    def test_preserved_schema_or_profile_bytes_cannot_drift(self):
        self.resource.write_text("changed")
        self.assertIn("runtime.compatibility_hash", self.codes())

    def test_external_symlink_and_traversal_are_rejected(self):
        self.resource.unlink()
        self.resource.symlink_to(Path(__file__).resolve())
        self.assertIn("runtime.contained", self.codes())
        self.report["files"]["../outside"] = self.report["files"][self.relative]
        self.save()
        self.assertIn("runtime.contained", self.codes())

    def test_alias_must_be_the_declared_relative_directory_link(self):
        alias = self.root / ".trae/skills"
        alias.unlink()
        alias.mkdir()
        self.assertIn("runtime.alias", self.codes())
        alias.rmdir()
        alias.symlink_to(self.root / ".agents/skills")
        self.assertIn("runtime.alias", self.codes())

    def test_missing_malformed_and_empty_provenance_fail_closed(self):
        self.report_path.unlink()
        self.assertIn("runtime.provenance", self.codes())
        for data in ("{}", "null", "[]", "{", '{"files": {}}'):
            self.report_path.write_text(data)
            self.assertIn("runtime.provenance", self.codes())

    def test_hash_requirement_cannot_reference_an_unlisted_file(self):
        self.report["preserve_bytes"].append(".agents/contracts/missing.json")
        self.save()
        self.assertIn("runtime.provenance", self.codes())

    def test_invalid_source_repository_types_return_findings(self):
        for value in (None, 42, [], {}, True):
            with self.subTest(value=value):
                self.report["source_repository"] = value
                self.save()
                self.assertIn("runtime.provenance", self.codes())

    def test_empty_source_paths_are_rejected(self):
        for value in ("", ".", "./"):
            with self.subTest(value=value):
                self.report["files"][self.relative]["source_path"] = value
                self.save()
                self.assertIn("runtime.provenance", self.codes())

    def test_unreadable_preserved_resource_returns_a_finding(self):
        original = Path.read_bytes

        def read_bytes(path):
            if path == self.resource:
                raise PermissionError("Fixture resource cannot be read")
            return original(path)

        with patch.object(Path, "read_bytes", read_bytes):
            self.assertIn("runtime.readable", self.codes())

    def test_new_local_runtime_dependency_is_required_and_portable(self):
        self.report["local_resources"] = [".agents/scripts/new-runtime.py"]
        self.save()
        self.assertIn("runtime.exists", self.codes())
        self.assertIn("runtime.portable", self.codes())

    def test_rule_owner_must_exist_and_semantics_cannot_change(self):
        relative = ".agents/contracts/rules.json"
        path = self.root / relative
        path.parent.mkdir(parents=True)
        rules = [{"id": "example", "owner_path": self.relative, "severity": "error"}]
        semantics = [{"id": "example", "severity": "error"}]
        self.report["rule_contract_sha256"] = hashlib.sha256(
            json.dumps(semantics, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        path.write_text(json.dumps({"rules": rules}))
        self.inventory.add(relative)
        self.save()
        self.assertEqual(self.codes(), set())
        rules[0]["owner_path"] = "missing.md"
        path.write_text(json.dumps({"rules": rules}))
        self.assertIn("runtime.rule_contract", self.codes())
        rules[0].update(owner_path=self.relative, severity="warning")
        path.write_text(json.dumps({"rules": rules}))
        self.assertIn("runtime.rule_contract", self.codes())

    def test_extracted_runtime_is_closed_without_parent_creative_files(self):
        report = json.loads((ROOT / ".agents/catalog/source-runtime.json").read_text())
        inventory = set(report["files"]) | set(report["aliases"]) | set(report["local_resources"])
        inventory.add(".agents/catalog/source-runtime.json")
        self.assertEqual(validate_runtime_resources(ROOT, inventory), [])
        for name in ("showcase-html", "scene-board-sheet", "microdrama-subtitles"):
            self.assertFalse((ROOT / f".agents/skills/{name}/SKILL.md").exists())
        self.assertFalse((ROOT / ".agents/scripts/evaluate_skill_quality.py").exists())

    def test_helper_runtime_version_matches_studio_pin(self):
        import studio_project

        versions = json.loads((ROOT / ".agents/catalog/runtime-versions.json").read_text())
        self.assertEqual(versions["hyperframes"], studio_project.HYPERFRAMES_VERSION)


if __name__ == "__main__":
    unittest.main()
