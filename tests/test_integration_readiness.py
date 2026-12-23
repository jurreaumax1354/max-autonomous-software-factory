"""Requires the two existing custody trees. No builds, grants, browser or dispatch."""
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from factory.runtime.product_intake import _digest
from tools import integration_readiness as audit


@unittest.skipUnless(os.getenv("PWA_CUSTODY_A") and os.getenv("PWA_CUSTODY_B"),
                     "pinned Proof World PWA custody trees required")
class ReadinessTests(unittest.TestCase):
    a = "e103d6adca6e22737538c28697253c4525c429eb5fa024778744e14d5de20c16"
    b = "a081282aeb4480e0df76a662a98d42c6b0928a72c3fdde34acfcdab8d819425b"

    def setUp(self):
        self.first = Path(os.environ["PWA_CUSTODY_A"])
        self.second = Path(os.environ["PWA_CUSTODY_B"])

    def test_independent_receipts_and_shared_parent(self):
        report = audit.assess((self.first, self.a), (self.second, self.b))
        self.assertEqual(report["comparison"], {"web": "SAME_ATTEMPT", "web+pwa": "OBSERVED_EQUAL"})
        for run in report["runs"]:
            self.assertNotEqual(run["web"]["binding"]["plan"], run["web+pwa"]["binding"]["plan"])
            for entry in run.values():
                self.assertEqual(entry["handoff"]["candidate"]["build_id"], entry["binding"]["plan"])
                self.assertFalse(entry["handoff"]["authorized"] or entry["grant_reusable"])

    def test_replayed_pin_quarantines_only_derivative(self):
        result, _ = audit.inspect(self.second, self.a)
        self.assertEqual(result["web+pwa"]["status"], "QUARANTINED")
        self.assertIn("binding", result["web"])

    def test_missing_parent_invalidates_dependent(self):
        with TemporaryDirectory() as tmp:
            tree = shutil.copytree(self.first, Path(tmp) / "copy")
            next((tree / "jobs").glob("*/site.zip")).unlink()
            rows, records = audit.inspect(tree, self.a)
            self.assertFalse(records)
            self.assertEqual({row["status"] for row in rows.values()}, {"QUARANTINED"})

    def test_rebound_receipt_rejected(self):
        index = json.loads((self.first / "pwa/index.json").read_bytes())
        folder = self.first / "pwa" / index["branches"]["web+pwa"]["job"]
        proof = json.loads((folder / "qualification.json").read_bytes())
        original = json.loads((folder / "acceptance.json").read_bytes())
        for field in ("source", "plan", "recipe_sha256", "target", "production_plan", "artifact_sha256"):
            receipt = deepcopy(original)
            receipt["result"][field] = "changed"
            receipt["result_sha256"] = _digest(receipt["result"])
            index["branches"]["web+pwa"]["evidence_sha256"]["acceptance.json"] = _digest(receipt)
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "receipt result"):
                audit.candidate(index, "web+pwa", proof, receipt)

    def _derivative(self):
        index = json.loads((self.first / "pwa/index.json").read_bytes())
        row = index["branches"]["web+pwa"]
        folder = self.first / "pwa" / row["job"]
        proof = json.loads((folder / "qualification.json").read_bytes())
        receipt = json.loads((folder / "acceptance.json").read_bytes())
        return index, row, proof, receipt

    def _repin(self, row, proof, receipt):
        receipt["result_sha256"] = _digest(receipt["result"])
        proof["evidence_sha256"]["acceptance.json"] = _digest(receipt)
        row["evidence_sha256"] = proof["evidence_sha256"]
        row["qualification_sha256"] = _digest(proof)

    def test_earlier_package_decision_cannot_approve_acceptance(self):
        index, row, proof, receipt = self._derivative()
        old = next(d for d in proof["authorization"] if d["task"].endswith("/package"))
        receipt["authorization"] = {k: old[k] for k in receipt["authorization"]}
        self._repin(row, proof, receipt)
        with self.assertRaisesRegex(ValueError, "acceptance decision"):
            audit.candidate(index, "web+pwa", proof, receipt)

    def test_reused_decision_identifier(self):
        index, row, proof, receipt = self._derivative()
        proof["authorization"][0]["decision_id"] = receipt["authorization"]["decision_id"]
        row["authorization"] = proof["authorization"]
        self._repin(row, proof, receipt)
        with self.assertRaisesRegex(ValueError, "acceptance decision"):
            audit.candidate(index, "web+pwa", proof, receipt)

    def test_parent_and_eligibility_substitution(self):
        for key in ("parent_index_sha256", "eligibility_sha256"):
            index, row, proof, receipt = self._derivative()
            receipt["result"][key] = "a" * 64
            self._repin(row, proof, receipt)
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "parent lineage"):
                audit.candidate(index, "web+pwa", proof, receipt)

    def test_altered_acceptance_history(self):
        for field, value in (("accepted_at", "2026-01-01T00:00:00Z"), ("job", "wrong-job")):
            index, row, proof, receipt = self._derivative()
            receipt[field] = value
            self._repin(row, proof, receipt)
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "acceptance history"):
                audit.candidate(index, "web+pwa", proof, receipt)

    def test_cancelled_history_is_not_complete(self):
        index, row, proof, receipt = self._derivative()
        proof["cancelled"] = True
        self._repin(row, proof, receipt)
        with self.assertRaisesRegex(ValueError, "acceptance history"):
            audit.candidate(index, "web+pwa", proof, receipt)

    def test_replayed_run_is_not_independent_reproduction(self):
        result = audit.assess((self.first, self.a), (self.first, self.a))
        self.assertEqual(result["comparison"]["web+pwa"], "SAME_ATTEMPT")

    def test_missing_parent_index_quarantines_both(self):
        with TemporaryDirectory() as tmp:
            tree = shutil.copytree(self.first, Path(tmp) / "copy")
            (tree / "jobs/index.json").unlink()
            rows, records = audit.inspect(tree, self.a)
            self.assertFalse(records)
            self.assertEqual([r["status"] for r in rows.values()], ["QUARANTINED"] * 2)

    def test_expiry_boundary(self):
        index = json.loads((self.first / "pwa/index.json").read_bytes())
        folder = self.first / "pwa" / index["branches"]["web+pwa"]["job"]
        proof = json.loads((folder / "qualification.json").read_bytes())
        receipt = json.loads((folder / "acceptance.json").read_bytes())
        receipt["expires_at"] = receipt["accepted_at"]
        index["branches"]["web+pwa"]["evidence_sha256"]["acceptance.json"] = _digest(receipt)
        with self.assertRaisesRegex(ValueError, "acceptance time"):
            audit.candidate(index, "web+pwa", proof, receipt)
