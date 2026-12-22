"""Temporary contract examples only. No actual approvals, signing or network."""

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools import owner_attestations as a


class AttestationTests(unittest.TestCase):
    def blob(self, text):
        data = text.encode()
        digest = sha256(data).hexdigest()
        (self.root / digest).write_bytes(data)
        return digest

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.policy = a.strict_json(a.POLICY.read_bytes())
        self.policy["review_sha256"] = None
        self.now = datetime(2026, 1, 10, tzinfo=timezone.utc)
        self.context = dict(environment_id="lab-1", project="project-1", job="job-1")
        self.records = []
        for key, spec in self.policy["owners"].items():
            bindings = {field: self.context.get(field, f"ref:{field}") for field in a.FIELDS[key].split()}
            self.records.append(dict(
                version=1, owner=key, id=f"record:{key}", approver=f"person:{key}",
                role=spec["role"], system=spec["system"], interface=spec["interface"],
                authority_basis=f"appointment:{key}", repositories=self.policy["repositories"].copy(),
                environment="nonproduction", endpoint="ref:endpoint",
                scope=dict(**self.context, permission=spec["action"], bindings=bindings),
                exclusions=a.EXCLUSIONS.copy(), revocation_method="ref:withdraw",
                issued_at="2026-01-01T00:00:00Z", expires_at="2026-01-30T00:00:00Z",
                decision="APPROVE", evidence={k: self.blob(f"unit:{key}:{k}")
                                              for k in a.COMMON | set(spec["evidence"])}))
        self.first = self.records[0]
        self.first["scope"]["bindings"]["audience"] = "ref:endpoint"
        self.review = dict(version=1, verifier="person:independent", verified_at="2026-01-09T00:00:00Z",
                           valid_until="2026-01-11T00:00:00Z", context=self.context.copy(), records={})
        self.refresh()

    def refresh(self):
        for r in self.records:
            self.review["records"][r["owner"]] = dict(
                record_sha256=a.fingerprint(r), approver=r["approver"], authority_basis=r["authority_basis"],
                authority_until=r["expires_at"], status="CONFIRMED",
                verification_evidence=self.blob("unit:review:" + r["owner"]))

    def report(self, records=None, *, pin=True):
        if pin:
            self.policy["review_sha256"] = self.blob(json.dumps(self.review))
        report = a.register(self.records if records is None else records, self.root, self.policy, self.now)
        self.assertEqual(report["activation"], "DISABLED")
        self.assertEqual(report["operational_connection"], "BLOCKED")
        return report

    def first_row(self):
        report = self.report()
        self.assertFalse(report["all_owners_verified"])
        return report["owners"]["beemax"]

    def test_six_independent_matches_cannot_activate_or_change_profile(self):
        original = a.PROFILE.read_bytes()
        self.assertTrue(self.report()["all_owners_verified"])
        self.assertFalse(self.report(self.records[:-1])["all_owners_verified"])
        self.assertEqual(original, a.PROFILE.read_bytes())

    def test_separately_reviewed_audience_mismatch_blocks_joint_clearance(self):
        self.first["scope"]["bindings"]["audience"] = "ref:wrong"
        self.refresh()
        self.assertEqual(self.first_row()["state"], "CONFLICTED")
        self.assertIn("mismatch:factory.audience", self.report()["joint_discrepancies"])

    def test_review_cannot_be_backdated_or_use_owner_evidence_only(self):
        self.review["verified_at"] = "2025-12-31T00:00:00Z"
        self.assertEqual(self.first_row()["deficiency"], "premature_review")
        self.review["verified_at"] = "2026-01-09T00:00:00Z"
        self.review["records"]["beemax"]["verification_evidence"] = "0" * 64
        self.assertEqual(self.first_row()["deficiency"], "missing_evidence")

    def test_dispatch_is_not_an_owner_decision(self):
        spec = self.policy["owners"]["beemax"]
        self.assertEqual(self.report([])["owners"]["beemax"]["state"], "REQUEST_PREPARED")
        spec["packet"] = "missing"
        self.assertEqual(self.report([])["owners"]["beemax"]["state"], "NOT_REQUESTED")
        spec["dispatch_reference"] = "dispatch:1"
        self.assertEqual(self.report([])["owners"]["beemax"]["state"], "AWAITING_OWNER")

    def test_supplied_review_without_trusted_pin_and_self_report_are_insufficient(self):
        self.blob(json.dumps(self.review))
        row = self.report(pin=False)["owners"]["beemax"]
        self.assertEqual(row["state"], "OWNER_APPROVED_UNVERIFIED")
        self.assertIsNone(row["approver"])
        self.first["verification"] = "VERIFIED"
        self.assertEqual(self.first_row()["deficiency"], "invalid_fields")

    def test_mismatches_even_if_hashed_into_review(self):
        for field, value in (("approver", ""), ("approver", "person:synthetic-user"),
                             ("approver", "person:mock-operator"), ("role", "other"),
                             ("environment", "production"), ("exclusions", []), ("version", True),
                             ("repositories", {}), ("repositories", {"foreign": "abcd"}),
                             ("repositories", {k: "0"*40 for k in self.policy["repositories"]}),
                             ("scope", {}), ("scope", {**self.first["scope"], "job": "different"}),
                             ("scope", {**self.first["scope"], "permission": "publish"})):
            with self.subTest(field=field, value=value):
                old = self.first[field]
                self.first[field] = value
                self.refresh()
                self.assertIsNone(self.first_row()["approver"])
                self.first[field] = old

    def test_missing_identity_and_incomplete_bindings(self):
        del self.first["approver"]
        self.assertEqual(self.first_row()["deficiency"], "invalid_fields")
        self.first["approver"] = "person:beemax"
        del self.first["scope"]["bindings"]["transport"]
        self.assertEqual(self.first_row()["deficiency"], "invalid_fields")

    def test_unverified_authority_and_invalid_delegation(self):
        proof = self.review["records"]["beemax"]
        for field, value in (("authority_basis", "other"), ("authority_until", "2026-01-11T00:00:00Z"),
                             ("status", "PENDING"), ("approver", "person:other"),
                             ("verification_evidence", self.first["evidence"]["decision"])):
            with self.subTest(field=field):
                old = proof[field]
                proof[field] = value
                self.assertIsNone(self.first_row()["approver"])
                proof[field] = old

    def test_self_review_and_stale_snapshot(self):
        for field, value in (("verifier", self.first["approver"]), ("valid_until", "2026-01-10T00:00:00Z")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.review = {**self.review, field: value}
                self.report()
            self.review["verifier"] = "person:independent"

    def test_expiry_revocation_and_denial(self):
        proof = self.review["records"]["beemax"]
        proof["status"] = "REVOKED"
        self.assertEqual(self.first_row()["state"], "REVOKED")
        self.first["decision"] = "DENY"
        self.refresh()
        self.assertEqual(self.first_row()["state"], "DENIED")
        self.first["expires_at"] = "2026-01-10T00:00:00Z"
        self.assertEqual(self.first_row()["state"], "EXPIRED")

    def test_conflict_duplicate_and_cross_owner_id_reuse(self):
        self.records.append({**self.first, "decision": "DENY", "id": "another"})
        self.assertEqual(self.first_row()["state"], "CONFLICTED")
        self.records.pop()
        self.records[1]["id"] = self.first["id"]
        self.assertEqual(self.first_row()["state"], "CONFLICTED")
        self.assertEqual(self.report()["owners"]["icvs"]["state"], "CONFLICTED")

    def test_changed_endpoint_and_substituted_review(self):
        self.first["endpoint"] = "other"
        self.assertEqual(self.first_row()["deficiency"], "review_mismatch")
        (self.root / self.policy["review_sha256"]).write_text("{}")
        with self.assertRaises(ValueError):
            self.report(pin=False)

    def test_missing_mismatched_and_unsafe_evidence(self):
        refs = self.first["evidence"]
        path = self.root / refs["identity"]
        path.write_text("altered")
        self.assertEqual(self.first_row()["deficiency"], "digest_mismatch")
        path.unlink()
        self.assertEqual(self.first_row()["deficiency"], "missing_evidence")
        refs["identity"] = "../escape"
        self.assertEqual(self.first_row()["deficiency"], "invalid_digest")
        del refs["identity"]
        self.assertEqual(self.first_row()["deficiency"], "invalid_fields")

    def test_duplicate_json_and_extra_owner_rejected(self):
        with self.assertRaises(ValueError):
            a.strict_json(b'{"decision":"DENY","decision":"APPROVE"}')
        with self.assertRaises(ValueError):
            self.report([dict(self.first, owner="foreign")])
