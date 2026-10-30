import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/scripts"))
SPEC = importlib.util.spec_from_file_location(
    "workspace_validation", ROOT / ".agents/scripts/validate_workspace.py"
)
validation = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = validation
SPEC.loader.exec_module(validation)


class WorkspaceValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.skill = self.root / ".agents/skills/example/SKILL.md"
        self.skill.parent.mkdir(parents=True)
        self.skill.write_text(
            "---\nname: example\ndescription: A useful example.\n---\n# Example\n"
        )

    def test_reference_to_omitted_skill_is_reported_outside_excluded_skills(self):
        catalog_dir = self.root / ".agents/catalog"
        catalog_dir.mkdir(parents=True)
        (catalog_dir / "omitted-skills.json").write_text(
            json.dumps({"schema_version": 1, "omitted": ["audio-dubbing"]})
        )
        (self.skill.parent / "notes.md").write_text("Use `audio-dubbing` for dubs.\n")
        findings = validation.omitted_skill_findings(
            self.root, {"example": {"kind": "leaf"}}
        )
        self.assertEqual([item.rule_id for item in findings], ["references.omitted_skill"])
        self.assertEqual(findings[0].line, 1)

    def test_omitted_skill_check_skips_vendored_skills_and_absent_manifest(self):
        (self.skill.parent / "notes.md").write_text("Use `audio-dubbing`.\n")
        self.assertEqual(
            validation.omitted_skill_findings(self.root, {"example": {"kind": "leaf"}}), []
        )
        catalog_dir = self.root / ".agents/catalog"
        catalog_dir.mkdir(parents=True)
        (catalog_dir / "omitted-skills.json").write_text(
            json.dumps({"schema_version": 1, "omitted": ["audio-dubbing"]})
        )
        self.assertEqual(
            validation.omitted_skill_findings(
                self.root, {"example": {"kind": "vendored"}}
            ),
            [],
        )

    def test_valid_metadata_and_name(self):
        self.assertEqual(validation.validate_skill(self.skill)[1], [])

    def test_empty_omission_list_does_not_match_every_line(self):
        catalog_dir = self.root / ".agents/catalog"
        catalog_dir.mkdir(parents=True)
        (catalog_dir / "omitted-skills.json").write_text(
            json.dumps({"schema_version": 1, "omitted": []})
        )
        self.assertEqual(
            validation.omitted_skill_findings(self.root, {"example": {"kind": "leaf"}}),
            [],
        )

    def test_invalid_descriptions_return_workspace_findings_without_crashing(self):
        catalog_dir = self.root / ".agents/catalog"
        catalog_dir.mkdir(parents=True)
        (self.root / ".agents/contracts").mkdir()
        (self.root / ".agents/contracts/rules.json").write_text('{"rules": []}')
        (self.root / "AGENTS.md").write_text("# Fixture\n")
        (self.root / "README.md").write_text("| **example** | Fixture. |\n")
        (self.root / "skills-lock.json").write_text(
            json.dumps({"skills": {"example": {"sourceType": "github"}}})
        )
        (catalog_dir / "skills.json").write_text(
            json.dumps({"skills": {"example": {"kind": "leaf", "description": "Fixture"}}})
        )
        for description in ("null", "12", "[]", "{}"):
            with self.subTest(description=description):
                self.skill.write_text(
                    f"---\nname: example\ndescription: {description}\n---\n# Fixture\n"
                )
                (catalog_dir / "integrity.json").write_text(
                    json.dumps({"files": validation.bundle_hashes(self.root)})
                )
                inventory = {
                    str(path.relative_to(self.root))
                    for path in self.root.rglob("*") if path.is_file()
                }
                _, findings = validation.validate_workspace(self.root, inventory)
                self.assertIn("metadata.description", {item.rule_id for item in findings})

    def test_invalid_omission_names_are_rejected(self):
        catalog_dir = self.root / ".agents/catalog"
        catalog_dir.mkdir(parents=True)
        path = catalog_dir / "omitted-skills.json"
        for omitted in (None, "example", [""], [" "], [12], [{}]):
            with self.subTest(omitted=omitted):
                path.write_text(json.dumps({"omitted": omitted}))
                with self.assertRaisesRegex(ValueError, "nonempty names"):
                    validation.omitted_skill_findings(self.root, {})

    def test_invalid_yaml_and_name_return_diagnostics(self):
        self.skill.write_text("---\nname: example\ndescription: invalid: value\n---\n")
        self.assertTrue(validation.validate_skill(self.skill)[1])
        self.skill.write_text("---\nname: different\ndescription: Example\n---\n")
        self.assertTrue(validation.validate_skill(self.skill)[1])

    def test_missing_and_untracked_runtime_reference_fail(self):
        doc = self.root / "AGENTS.md"
        doc.write_text("[Contract](.agents/contracts/policy.md)\n")
        findings = validation.validate_links(self.root, [doc], {"AGENTS.md"})
        self.assertTrue(findings)
        target = self.root / ".agents/contracts/policy.md"
        target.parent.mkdir(parents=True)
        target.write_text("# Policy\n")
        self.assertTrue(validation.validate_links(self.root, [doc], {"AGENTS.md"}))
        self.assertEqual(
            validation.validate_links(
                self.root, [doc], {"AGENTS.md", ".agents/contracts/policy.md"}
            ),
            [],
        )

    def test_example_code_links_are_not_runtime_dependencies(self):
        doc = self.root / "AGENTS.md"
        doc.write_text(
            "```markdown\n[Example](image_1)\n```\n[Web](https://example.com)\n"
        )
        self.assertEqual(validation.validate_links(self.root, [doc], {"AGENTS.md"}), [])

    def test_legacy_evaluation_expectations_load_without_rewriting(self):
        path = self.root / "evals.json"
        body = {
            "skill_name": "example",
            "evals": [{"id": 1, "prompt": "Do it", "expectations": ["Useful result"]}],
        }
        path.write_text(json.dumps(body))
        cases = validation.load_evaluations(path)
        self.assertEqual(cases[0]["assertions"], ["Useful result"])
        self.assertEqual(json.loads(path.read_text()), body)

    def test_invalid_eval_case_fails(self):
        path = self.root / "evals.json"
        path.write_text('{"evals": [{"id": 1, "prompt": ""}]}')
        with self.assertRaises(ValueError):
            validation.load_evaluations(path)


if __name__ == "__main__":
    unittest.main()
