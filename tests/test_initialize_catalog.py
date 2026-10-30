from __future__ import annotations

import copy
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/scripts"))

import initialize_catalog


class InitializeCatalogTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.catalog_dir = self.root / ".agents/catalog"
        self.catalog_dir.mkdir(parents=True)
        self.skill = self.root / ".agents/skills/example/SKILL.md"
        self.skill.parent.mkdir(parents=True)
        self.skill.write_text("---\nname: example\ndescription: Inspect a fixture.\n---\n# Fixture\n")
        self.readme = self.root / "README.md"
        self.readme.write_text("# Fixture\n\n| **example** | Parent-owned summary. |\n")
        self.report = {
            "source_revision": "a" * 40,
            "files": {".agents/skills/example/SKILL.md": {}},
            "upstream_metadata": {
                ".agents/catalog/skills.json": {
                    "skills": {"example": {"kind": "leaf", "source_revision": "workspace"}},
                },
                "skills-lock.json": {
                    "skills": {"example": {
                        "sourceType": "local", "source": "./local", "computedHash": "old",
                    }},
                },
            },
        }
        self.save()
        self.parent_patch = patch.object(initialize_catalog, "PARENT_SKILLS", set())
        self.parent_patch.start()
        self.addCleanup(self.parent_patch.stop)

    def save(self):
        (self.catalog_dir / "source-runtime.json").write_text(json.dumps(self.report))

    def test_outputs_use_parent_rows_and_current_local_hash_without_writes(self):
        before = self.readme.read_bytes()
        outputs = initialize_catalog.initial_outputs(self.root)
        self.assertEqual(self.readme.read_bytes(), before)
        self.assertNotIn(self.readme, outputs)
        catalog = json.loads(outputs[self.catalog_dir / "skills.json"])
        self.assertEqual(catalog["skills"]["example"]["readme_summary"], "Parent-owned summary.")
        lock = json.loads(outputs[self.root / "skills-lock.json"])
        self.assertEqual(
            lock["skills"]["example"]["computedHash"],
            hashlib.sha256(self.skill.read_bytes()).hexdigest(),
        )
        self.assertFalse((self.root / "skills-lock.json").exists())

    def test_missing_parent_skills_fail_before_writing(self):
        with (
            patch.object(initialize_catalog, "PARENT_SKILLS", {"pending"}),
            self.assertRaisesRegex(ValueError, "pending"),
        ):
            initialize_catalog.initial_outputs(self.root)
        self.assertFalse((self.root / "skills-lock.json").exists())

    def test_missing_duplicate_or_empty_readme_rows_fail(self):
        row = self.readme.read_text()
        for content in ("# No rows", row + row, "| **example** |  |\n"):
            self.readme.write_text(content)
            with self.assertRaises(ValueError):
                initialize_catalog.initial_outputs(self.root)

    def test_existing_catalog_is_not_overwritten(self):
        path = self.catalog_dir / "skills.json"
        path.write_text("parent work")
        with self.assertRaisesRegex(ValueError, "already exists"):
            initialize_catalog.initial_outputs(self.root)
        self.assertEqual(path.read_text(), "parent work")

    def test_dangling_catalog_symlink_is_not_replaced(self):
        path = self.catalog_dir / "skills.json"
        path.symlink_to("unavailable.json")
        with self.assertRaisesRegex(ValueError, "already exists"):
            initialize_catalog.initial_outputs(self.root)
        self.assertTrue(path.is_symlink())
        self.assertEqual(path.readlink(), Path("unavailable.json"))

    def test_cli_preserves_file_created_after_preflight(self):
        path = self.catalog_dir / "skills.json"
        outputs = initialize_catalog.initial_outputs(self.root)
        path.write_text("concurrent author")
        with (
            patch.object(initialize_catalog, "initial_outputs", return_value=outputs),
            patch.object(sys, "argv", ["initialize_catalog", "--root", str(self.root), "--write"]),
            redirect_stdout(io.StringIO()) as output,
        ):
            status = initialize_catalog.main()
        self.assertEqual(status, 1, output.getvalue())
        self.assertIn("error", json.loads(output.getvalue()))
        self.assertEqual(path.read_text(), "concurrent author")
        self.assertFalse((self.root / "skills-lock.json").exists())
        self.assertEqual(list(self.catalog_dir.glob(".catalog-*")), [])

    def test_atomic_writer_can_replace_when_explicitly_requested(self):
        path = self.catalog_dir / "skills.json"
        path.write_text("old")
        initialize_catalog.write_atomic(path, "new", overwrite=True)
        self.assertEqual(path.read_text(), "new")
        self.assertEqual(list(self.catalog_dir.glob(".catalog-*")), [])

    def test_exclusive_atomic_writer_preserves_symlinks_and_their_targets(self):
        path = self.catalog_dir / "skills.json"
        target = self.catalog_dir / "other.json"
        for existing in (False, True):
            with self.subTest(existing=existing):
                if existing:
                    target.write_text("other author")
                path.symlink_to(target.name)
                with self.assertRaises(FileExistsError):
                    initialize_catalog.write_atomic(path, "new", overwrite=False)
                self.assertTrue(path.is_symlink())
                if existing:
                    self.assertEqual(target.read_text(), "other author")
                else:
                    self.assertFalse(target.exists())
                path.unlink()
                self.assertEqual(list(self.catalog_dir.glob(".catalog-*")), [])

    def test_upstream_github_hash_is_not_replaced_with_overlay_hash(self):
        record = self.report["upstream_metadata"]["skills-lock.json"]["skills"]["example"]
        record.update(sourceType="github", computedHash="b" * 64)
        before = copy.deepcopy(self.report)
        self.save()
        outputs = initialize_catalog.initial_outputs(self.root)
        lock = json.loads(outputs[self.root / "skills-lock.json"])
        self.assertEqual(lock["skills"]["example"]["computedHash"], "b" * 64)
        self.assertEqual(self.report, before)

    def test_cli_initializes_complete_fixture_without_touching_readme(self):
        names = {
            "ai-live-avatar", "live-avatar-dialogue", "seedream-avatar-portrait",
            "omnihuman-prompt", "avatar-audio-conform", "seedream-prompt", "seed-audio-prompt",
        }
        rows = self.readme.read_text()
        for name in sorted(names):
            path = self.root / f".agents/skills/{name}/SKILL.md"
            path.parent.mkdir(parents=True)
            path.write_text(f"---\nname: {name}\ndescription: Test fixture.\n---\n# Fixture\n")
            rows += f"| **{name}** | Test fixture summary. |\n"
        self.readme.write_text(rows)
        result = subprocess.run(
            [
                sys.executable, str(ROOT / ".agents/scripts/initialize_catalog.py"),
                "--root", str(self.root), "--write",
            ],
            check=False, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.readme.read_text(), rows)
        lock = json.loads((self.root / "skills-lock.json").read_text())
        self.assertEqual(set(lock["skills"]), names | {"example"})


if __name__ == "__main__":
    unittest.main()
