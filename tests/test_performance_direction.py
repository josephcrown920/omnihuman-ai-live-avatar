"""Integration contracts and synthetic review gates, not generated-media QA."""

from __future__ import annotations

import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/scripts"))

import operation_store
import validate_request as validation

RULES = ("acting.plan_bound", "fight.readable_exchange")


class PerformanceReviewGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="performance-gate-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "studio").mkdir()
        (self.root / "project.md").write_text("---\napproval_mode: approve_for_me\n---\n")
        prompt = b"Fictional A steps aside; B stops and waits in a held wide shot.\n"
        (self.root / "prompt.md").write_bytes(prompt)
        self.request = {
            "schema_version": 2,
            "operation_id": "performance-fixture-v01",
            "asset_id": "s01_sh010_t01_v01",
            "transport": "ark-mcp",
            "model": "dreamina-seedance-2-5-260628",
            "operation": "generate",
            "approval_mode": "approve_for_me",
            "project_sha256": hashlib.sha256((self.root / "project.md").read_bytes()).hexdigest(),
            "prompt_file": "prompt.md",
            "prompt_sha256": hashlib.sha256(prompt).hexdigest(),
            "references": [],
            "params": {"resolution": "480p", "draft": True, "duration": 5},
            "submission_status": "prepared",
            "provider_task_id": None,
            "provider_status": None,
            "review_status": "not_started",
            "cost": {"estimated": None, "confirmed": None, "currency": "USD"},
        }
        self.request["request_sha256"] = validation.compute_request_hash(
            prompt, [], self.request["model"], "generate", self.request["params"],
            approval_mode=self.request["approval_mode"],
            project_sha256=self.request["project_sha256"], schema_version=2,
        )
        self.caps = {
            "model": self.request["model"],
            "source": "synthetic test schema, not live capability evidence",
            "verified_at": "2026-10-27T00:00:00Z",
            "operations": ["generate"],
            "parameters": {
                "resolution": {"enum": ["480p"]},
                "draft": {"const": True},
                "duration": {"type": "integer"},
            },
            "reference_roles": [],
            "max_references": 0,
        }
        self.review = {
            "schema_version": 1,
            "request_sha256": self.request["request_sha256"],
            "reviewer_status": "complete",
            "checks": [
                {"rule_id": rule, "status": "pass", "evidence": "Synthetic declared check."}
                for rule in RULES
            ],
        }
        self.assertEqual(validation.validate_request(self.root, self.request, self.caps), [])

    def prepare(self, review):
        operation_store.prepare_operation(
            self.root, self.request, self.caps, review, list(RULES),
        )

    def test_required_performance_checks_pass_real_registration_without_submission(self):
        before = copy.deepcopy(self.request)
        self.assertEqual(
            validation.validate_review(self.review, self.request["request_sha256"], list(RULES)),
            [],
        )
        self.prepare(self.review)
        tasks = json.loads((self.root / "task_ids.json").read_text())["tasks"]
        self.assertEqual(tasks, [before])
        self.assertEqual(self.request, before)
        self.assertEqual(tasks[0]["submission_status"], "prepared")
        self.assertIsNone(tasks[0]["provider_task_id"])

    def test_missing_failed_skipped_or_empty_required_checks_block_registration(self):
        for index, rule in enumerate(RULES):
            for defect in ("missing", "fail", "not_applicable", "empty"):
                with self.subTest(rule=rule, defect=defect):
                    review = copy.deepcopy(self.review)
                    if defect == "missing":
                        review["checks"].pop(index)
                    elif defect == "empty":
                        review["checks"][index]["evidence"] = " "
                    else:
                        review["checks"][index]["status"] = defect
                    findings = validation.validate_review(
                        review, self.request["request_sha256"], list(RULES),
                    )
                    self.assertTrue(findings)
                    if defect == "missing":
                        self.assertTrue(any(
                            finding.rule_id == "review.complete_evidence"
                            and rule in finding.message for finding in findings
                        ))
                    else:
                        self.assertIn(rule, {finding.rule_id for finding in findings})
                    with self.assertRaises(ValueError):
                        self.prepare(review)
                    self.assertFalse((self.root / "task_ids.json").exists())

    def test_stale_incomplete_or_duplicate_review_cannot_register(self):
        for defect in ("stale", "incomplete", "duplicate"):
            with self.subTest(defect=defect):
                review = copy.deepcopy(self.review)
                if defect == "stale":
                    review["request_sha256"] = "0" * 64
                elif defect == "incomplete":
                    review["reviewer_status"] = "incomplete"
                else:
                    review["checks"].append(copy.deepcopy(review["checks"][0]))
                with self.assertRaises(ValueError):
                    self.prepare(review)
                self.assertFalse((self.root / "task_ids.json").exists())

    def test_non_applicable_checks_pass_only_when_not_required(self):
        for check in self.review["checks"]:
            check.update(
                status="not_applicable",
                evidence="Preservation-only relight; existing performance and exchange retained.",
            )
        self.assertEqual(
            validation.validate_review(self.review, self.request["request_sha256"], []),
            [],
        )
        self.assertEqual(
            {finding.rule_id for finding in validation.validate_review(
                self.review, self.request["request_sha256"], list(RULES),
            )},
            set(RULES),
        )


if __name__ == "__main__":
    unittest.main()
