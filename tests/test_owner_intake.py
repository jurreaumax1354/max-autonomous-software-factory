"""Explicitly synthetic intake rounds. All trust pins exist only inside temporary tests."""

import base64
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
from unittest import TestCase
from unittest.mock import patch

import test_owner_attestations as examples
from tools import owner_intake as intake


class IntakeTests(TestCase):
    def setUp(self):
        self.example = examples.AttestationTests()
        self.example.setUp()
        self.addCleanup(self.example.doCleanups)
        self.root = self.example.root
        self.store = self.root / "custody"
        self.store.mkdir(mode=0o700)
        self.path = self.store / "ledger.json"
        self.input = self.root / "incoming"
        self.ctx = intake.context()
        self.policy, self.trust = self.ctx["policy"], self.ctx["trust"]
        self.clock = self.enterContext(patch.object(intake, "datetime"))
        self.day(8)
        self.enterContext(patch.object(intake, "context", side_effect=lambda: deepcopy(self.ctx)))
        self.execute("init")

    def day(self, day):
        self.clock.now.return_value = datetime(2026, 1, day, tzinfo=timezone.utc)

    def execute(self, command="sync", **args):
        result = intake.run(self.store, command, source=self.root, **args)
        self.assertEqual(result["register"]["activation"], "DISABLED")
        self.assertEqual(result["register"]["operational_connection"], "BLOCKED")
        return result

    def blob(self, value):
        return self.example.blob(json.dumps(value))

    def envelope(self, index=0):
        r = deepcopy(self.example.records[index])
        key = r["owner"]
        artifacts = {d: {"type": "text/plain", "base64": base64.b64encode(
            (self.root / d).read_bytes()).decode()} for d in r["evidence"].values()}
        return dict(version=1, packet=key, packet_sha256=self.ctx["packets"][key],
                    submission_id=f"unit-{key}", submitted_at="2026-01-05T00:00:00Z",
                    provenance="channel:unit", submitter=r["approver"], record=r, artifacts=artifacts)

    def receive(self, msg=None, authenticated=True, authenticator="person:custodian"):
        if msg is None:
            msg = self.envelope()
        self.input.write_text(json.dumps(msg))
        digest = sha256(self.input.read_bytes()).hexdigest()
        if authenticated:
            self.trust["receipts"][digest] = self.blob(dict(
                envelope=digest, submitter=msg["submitter"], provenance=msg["provenance"],
                authenticated_at="2026-01-06T00:00:00Z", authenticator=authenticator))
        return self.execute("receive", envelope=self.input)["events"][-1]["outcome"]

    def pin(self, count=1, reviewer="person:independent", revoked=False, bad_check=None):
        self.day(10)
        review = deepcopy(self.example.review)
        review["verifier"] = reviewer
        appointment = self.trust["reviewer_appointment"] = self.blob(dict(
            reviewer=reviewer, role="independent-owner-review", appointing_authority="person:appointing",
            start="2026-01-01T00:00:00Z", end="2026-01-31T00:00:00Z", revoked=False))
        proofs = {}
        for event in json.loads(self.path.read_bytes())["register"]["submissions"][:count]:
            key = event["packet"]
            proof = proofs[key] = review["records"][key]
            checks = dict.fromkeys(intake.CHECKS, "PASS")
            if revoked:
                proof["status"] = checks["revocation"] = "REVOKED"
            if bad_check:
                checks[bad_check] = "UNKNOWN"
            proof["verification_evidence"] = self.blob(dict(
                envelope=event["envelope"], receipt=event["receipt"], appointment=appointment, checks=checks))
        review["records"] = proofs
        self.policy["review_sha256"] = self.blob(review)

    def test_six_owner_lifecycle_and_no_activation(self):
        profile = intake.v1.PROFILE.read_bytes()
        for i, key in enumerate(self.policy["owners"]):
            spec = self.policy["owners"][key]
            spec["dispatch_reference"] = self.blob(dict(
                packet=key, packet_sha256=self.ctx["packets"][key],
                dispatched_at="2026-01-02T00:00:00Z", delivery_reference="delivery:unit"))
        self.assertEqual(self.execute()["register"]["owners"]["beemax"]["state"], "AWAITING_OWNER")
        for i in range(6):
            self.assertEqual(self.receive(self.envelope(i))["intake"], "ACCEPTED")
        ledger = self.execute("reconcile")
        for row in ledger["register"]["owners"].values():
            self.assertEqual(row["state"], "OWNER_APPROVED_UNVERIFIED")
            self.assertFalse(row["decision_authenticated"])
        self.pin(6)
        final = self.execute(checkpoint=ledger["head"])
        self.assertTrue(final["register"]["all_owners_verified"])
        self.assertEqual(final, self.execute("reconcile"))
        self.assertEqual(profile, intake.v1.PROFILE.read_bytes())

    def test_missing_malformed_and_unauthenticated(self):
        with self.assertRaises(FileNotFoundError):
            self.execute("receive", envelope=self.input)
        self.input.write_text('{"version":1,"version":2}')
        self.assertEqual(self.execute("receive", envelope=self.input)["events"][-1]["outcome"]["intake"], "REJECTED")
        self.assertEqual(self.receive(authenticated=False)["reason"], "no_authenticated_receipt")
        row = self.execute("reconcile")["register"]["owners"]["beemax"]
        self.assertIsNone(row["dispatched_at"])
        self.assertEqual((row["received"], row["accepted"]), (1, 0))

    def test_unknown_packet_owner_identity_and_self_review(self):
        for updates in ({"packet": "unknown"}, {"packet_sha256": "0"*64},
                        {"submitter": "person:synthetic-a"}, {"submitter": "person:other"},
                        {"review": "VERIFIED"}, {"version": True}):
            with self.subTest(updates=updates):
                self.assertEqual(self.receive({**self.envelope(), **updates})["intake"], "REJECTED")

    def test_wrong_implementation_scope_and_expiry(self):
        for changes in (dict(owner="foreign"), dict(approver="person:synthetic-actor"),
                        dict(authority_basis=""), dict(environment="production"), dict(repositories={}),
                        dict(interface="other"), dict(scope={}), dict(exclusions=[]),
                        dict(expires_at="2026-01-07T00:00:00Z"),
                        dict(repositories=dict.fromkeys(self.policy["repositories"], "a"*40))):
            with self.subTest(changes=changes):
                msg = self.envelope()
                msg["record"].update(changes)
                self.assertEqual(self.receive(msg)["intake"], "REJECTED")
        msg = self.envelope()
        msg["record"]["scope"]["permission"] = "publish"
        self.assertEqual(self.receive(msg)["intake"], "REJECTED")

    def test_artifact_contract(self):
        for case in ("unsafe", "missing", "altered", "type"):
            msg = self.envelope()
            d = msg["record"]["evidence"]["identity"]
            if case == "unsafe":
                msg["record"]["evidence"]["identity"] = "../not-allowed"
                msg["artifacts"]["../not-allowed"] = msg["artifacts"].pop(d)
            elif case == "missing":
                del msg["artifacts"][d]
            elif case == "altered":
                msg["artifacts"][d]["base64"] = "AAAA"
            else:
                msg["artifacts"][d]["type"] = "executable"
            self.assertEqual(self.receive(msg)["intake"], "REJECTED")
        self.assertEqual(self.execute("reconcile")["register"]["owners"]["beemax"]["accepted"], 0)

    def test_revocation_and_lease_end(self):
        self.receive()
        self.pin()
        self.assertEqual(self.execute()["register"]["owners"]["beemax"]["state"], "VERIFIED")
        self.pin(revoked=True)
        self.assertEqual(self.execute()["register"]["owners"]["beemax"]["state"], "REVOKED")
        self.day(31)
        self.assertEqual(self.execute()["register"]["owners"]["beemax"]["state"], "EXPIRED")

    def test_stale_review_cannot_survive_restart(self):
        self.receive()
        self.pin()
        self.execute()
        self.day(11)
        with self.assertRaisesRegex(ValueError, "stale_register"):
            self.execute("reconcile")
        report = self.execute()["register"]
        self.assertEqual(report["review_problem"], "stale_review")
        self.assertFalse(report["owners"]["beemax"]["currently_valid"])

    def test_independence_and_authority_required(self):
        self.receive()
        for name in ("person:beemax", "person:custodian", "person:appointing", "person:synthetic-x"):
            self.pin(reviewer=name)
            self.assertTrue(self.execute()["register"]["review_problem"])
        for check in intake.CHECKS:
            self.pin(bad_check=check)
            report = self.execute()["register"]
            self.assertEqual(report["review_problem"], "unsupported_review_finding")
            self.assertFalse(report["owners"]["beemax"]["currently_valid"])
        self.trust["reviewer_appointment"] = None
        self.assertTrue(self.execute()["register"]["review_problem"])

    def test_denial_conflict_duplicate_and_rewrapped_replay(self):
        msg = self.envelope()
        msg["record"]["decision"] = "DENY"
        self.receive(msg)
        self.assertEqual(self.execute("reconcile")["register"]["owners"]["beemax"]["state"], "DENIED")
        self.assertEqual(self.receive(msg)["reason"], "duplicate_submission")
        msg["submission_id"] = "changed"
        self.assertEqual(self.receive(msg)["reason"], "duplicate_submission")
        msg["record"].update(id="other", decision="APPROVE")
        self.assertEqual(self.receive(msg)["reason"], "duplicate_submission")
        prior = msg["record"]["evidence"]["decision"]
        digest = self.blob("unit:replacement")
        msg["record"]["evidence"]["decision"] = digest
        item = msg["artifacts"].pop(prior)
        item["base64"] = base64.b64encode((self.root / digest).read_bytes()).decode()
        msg["artifacts"][digest] = item
        self.receive(msg)
        self.assertEqual(self.execute("reconcile")["register"]["owners"]["beemax"]["state"], "CONFLICTED")

    def test_withdrawn_receipt_fences_previous_verification(self):
        self.receive()
        self.pin()
        self.assertTrue(self.execute()["register"]["owners"]["beemax"]["currently_valid"])
        self.trust["receipts"].clear()
        with self.assertRaisesRegex(ValueError, "policy_changed"):
            self.execute("reconcile")
        report = self.execute()["register"]
        self.assertEqual(report["review_problem"], "receipt_withdrawn")
        self.assertFalse(report["owners"]["beemax"]["currently_valid"])

    def test_reviewer_cannot_authenticate_a_different_owners_submission(self):
        self.receive()
        self.receive(self.envelope(1), authenticator="person:independent")
        self.pin()
        self.assertEqual(self.execute()["register"]["review_problem"], "reviewer_is_authenticator")

    def test_interrupted_commit_preserves_previous_head(self):
        prior = self.execute("reconcile")
        with patch("tools.owner_intake.os.replace", side_effect=InterruptedError):
            with self.assertRaises(InterruptedError):
                self.receive()
        self.assertEqual(json.loads(self.path.read_bytes()), prior)
        self.assertEqual(self.receive()["intake"], "ACCEPTED")
        self.assertEqual(len(self.execute("reconcile")["events"]), 2)

    def test_register_chain_and_checkpoint(self):
        self.receive()
        with self.assertRaisesRegex(ValueError, "checkpoint"):
            self.execute("reconcile", checkpoint="0"*64)
        original = json.loads(self.path.read_bytes())
        self.path.chmod(0o600)
        for section in ("events", "register", "head"):
            data = deepcopy(original)
            if section == "register":
                data[section]["activation"] = "ENABLED"
            elif section == "events":
                data[section][1]["previous"] = None
            else:
                data["head"] = "0"*64
            self.path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                self.execute("reconcile")

    def test_original_and_changed_evidence(self):
        event = self.receive()
        self.assertEqual(self.input.read_bytes(), (self.store / event["envelope"]).read_bytes())
        obj = self.store / self.example.first["evidence"]["identity"]
        obj.chmod(0o600)
        obj.write_bytes(b"altered")
        with self.assertRaises(ValueError):
            self.execute("reconcile")
