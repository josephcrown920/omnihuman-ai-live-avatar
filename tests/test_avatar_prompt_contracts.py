import hashlib
import re
import shlex
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/scripts"))

import studio_project as studio
import validate_request as validation


class AvatarPromptReferenceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        skill = (ROOT / ".agents/skills/omnihuman-prompt/SKILL.md").read_text()
        templates = re.findall(r"^```text\n(.*?)^```", skill, re.MULTILINE | re.DOTALL)
        self.assertEqual(len(templates), 1, "Expected one full motion prompt template")
        self.prompt = templates[0]
        self.references = []
        for name, media in (("portrait.png", "Image"), ("driving.wav", "Audio")):
            content = f"Synthetic {media.lower()} reference fixture".encode()
            (self.root / name).write_bytes(content)
            manifest = f"{Path(name).stem}.md"
            (self.root / manifest).write_text(
                f"---\nselected_variant: {name}\n---\nSynthetic selection only.\n"
            )
            self.references.append(
                {
                    "path": name,
                    "sha256": hashlib.sha256(content).hexdigest(),
                    "role": f"reference_{media.lower()}",
                    "binding": f"@{media} 1",
                    "approval_evidence": {
                        "manifest": manifest,
                        "field": "selected_variant",
                    },
                }
            )

    def findings(self, prompt):
        return validation.reference_findings(
            self.root, self.references, prompt, model="omnihuman"
        )

    def test_full_inline_labeled_motion_template_accepts_approved_fixture_references(self):
        self.assertEqual(self.findings(self.prompt), [])

    def test_removed_inline_labels_fail_even_with_approved_handoff_references(self):
        self.assertEqual(self.findings(self.prompt), [])
        for removed in (("@Image 1",), ("@Audio 1",), ("@Image 1", "@Audio 1")):
            with self.subTest(removed=removed):
                prompt = self.prompt
                for binding in removed:
                    self.assertIn(binding, prompt)
                    prompt = prompt.replace(binding, "")
                findings = self.findings(prompt)
                self.assertEqual(
                    {finding.rule_id for finding in findings},
                    {"references.ordered_bindings"},
                )
                self.assertEqual(
                    {finding.path for finding in findings if finding.path},
                    {
                        reference["path"]
                        for reference in self.references
                        if reference["binding"] in removed
                    },
                )

    def test_empty_motion_prompt_rejects_both_handoff_references(self):
        findings = self.findings("")
        self.assertEqual(
            {finding.rule_id for finding in findings},
            {"references.ordered_bindings"},
        )
        self.assertEqual(
            {finding.path for finding in findings if finding.path},
            {"portrait.png", "driving.wav"},
        )

    def test_inline_labels_do_not_replace_reference_approval(self):
        for reference in self.references:
            with self.subTest(reference=reference["path"]):
                manifest = self.root / reference["approval_evidence"]["manifest"]
                original = manifest.read_text()
                manifest.write_text("---\nselected_variant: auto\n---\n")
                try:
                    findings = self.findings(self.prompt)
                    self.assertEqual(
                        [(finding.rule_id, finding.path) for finding in findings],
                        [("approval.explicit_choice", reference["path"])],
                    )
                finally:
                    manifest.write_text(original)


class AvatarPromptPolicyTests(unittest.TestCase):
    def checklist_item(self, number):
        checklist = (
            ROOT / ".agents/skills/prompt-review/references/checklist-audio-dialogue.md"
        ).read_text()
        matches = re.findall(
            rf"^{number}\. (.*?)(?=\n\s*\n|\Z)",
            checklist,
            re.MULTILINE | re.DOTALL,
        )
        self.assertEqual(len(matches), 1, f"Expected checklist item {number}")
        return " ".join(matches[0].split())

    def test_documented_hf_forwarding_consumes_unit_before_project(self):
        routing = (ROOT / ".agents/contracts/routing.md").read_text()
        commands = re.findall(r"`(studio_project\.py hf [^`]+)`", routing)
        self.assertEqual(len(commands), 1)
        arguments = shlex.split(commands[0])[1:]
        self.assertEqual(
            arguments,
            ["hf", "--unit", "ID", "PROJECT", "preview", "--no-open", "--json"],
        )
        parsed = studio.build_parser().parse_args(arguments)
        self.assertEqual(parsed.command, "hf")
        self.assertEqual(parsed.unit, "ID")
        self.assertEqual(parsed.project, Path("PROJECT"))
        self.assertEqual(
            parsed.hyperframes_arguments, ["preview", "--no-open", "--json"]
        )

    def test_strict_audio_checklist_preserves_spoken_and_direction_languages(self):
        item = self.checklist_item(41)
        for requirement in (
            "Preserve the approved script language and code-switching.",
            "Nonspoken direction may use a different language according to user preference;",
            "do not translate locked dialogue to match it.",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, item)

    def test_strict_pronunciation_checklist_preserves_exact_locked_words(self):
        item = self.checklist_item(53)
        for requirement in (
            "Keep pronunciation direction outside the spoken line.",
            "A phonetic respelling inside speech requires explicit authorization to change that text;",
            "never require rewriting an approved name merely to pass review.",
            "Distinguish an anticipated issue from a heard failure",
            "verify the actual result by listening.",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, item)


if __name__ == "__main__":
    unittest.main()
