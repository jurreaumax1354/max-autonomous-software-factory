"""Behavioral qualification with a scoped synthetic authority, no live routes."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from factory.core.models import JobId
from factory.runtime.bemax_interop import FactoryInbox
from factory.runtime.local import digest
from tools.bemax_factory_fixture import JOB, PEER, SyntheticProvider, SyntheticResolver, prepared


class BemaxFactoryInteropTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.provider = SyntheticProvider(self.root)
        self.resolver = SyntheticResolver(self.provider)
        self.inbox = FactoryInbox(self.root, self.resolver)
        self.proposal = prepared()
        self.correlation = self.proposal["correlation_id"]

    def submit(self):
        return self.inbox.submit(PEER, self.proposal)

    def test_independently_authorized_exact_job_returns_verified_result(self):
        ack = self.submit()
        self.assertEqual((ack["state"], ack["job_id"]), ("accepted", JOB))
        self.assertNotIn("artifact", self.inbox.read(PEER, JOB, self.correlation, result=True))
        self.inbox.run_next()
        result = self.inbox.read(PEER, JOB, self.correlation, result=True)
        self.assertEqual(result["state"], "completed")
        self.assertEqual(result["correlation_id"], self.correlation)
        self.assertEqual(result["request_id"], self.proposal["request_id"])
        self.assertEqual(result["gate_b_sim"]["result"], "GATE_B_SIM_BLOCKED")
        self.assertEqual(result["gate_b_ext"], "BLOCKED")
        self.assertEqual(result["gate_a"]["result"], "PASSED")
        for name in ("artifact", "manifest", "audit", "report"):
            self.assertEqual(result[name]["sha256"], digest(self.root / JOB / result[name]["path"]))
        self.assertTrue(all(item["allowed"] for item in result["authorization"]))
        self.assertIn({"type": "task_passed", "action": "complete"}, result["stage_events"])

    def test_missing_denied_expired_revoked_or_wrong_identity_never_dispatches(self):
        missing = {**self.proposal, "grant_reference": "unknown"}
        self.assertFalse(self.inbox.submit(PEER, missing)["accepted"])
        self.assertFalse(self.inbox.submit("other-peer", self.proposal)["accepted"])
        cases = (("denied", frozenset({"submit"})), ("expired", True), ("revoked", True))
        for attr, value in cases:
            with self.subTest(attr=attr):
                saved = getattr(self.provider, attr)
                setattr(self.provider, attr, value)
                self.assertFalse(self.submit()["accepted"])
                setattr(self.provider, attr, saved)
        self.inbox.run_next()
        self.assertEqual(list(self.root.iterdir()), [])

    def test_changed_objective_request_id_and_scope_do_not_expand_grant(self):
        for key, value in (("product_name", "Changed product"), ("target", "web"),
                           ("request_id", "foreign"), ("scope", "external-publish"),
                           ("icv_assignments", ["operational-icv"])):
            with self.subTest(key=key):
                self.assertFalse(self.inbox.submit(PEER, {**self.proposal, key: value})["accepted"])
        self.assertEqual(list(self.root.iterdir()), [])

    def test_duplicate_does_not_manufacture_twice_and_conflicts_do_not_dispatch(self):
        self.assertFalse(self.submit()["replayed"])
        self.assertTrue(self.submit()["replayed"])
        changed = {**self.proposal, "product_name": "Another objective"}
        self.resolver.binding = SyntheticResolver(self.provider, changed).binding
        self.assertEqual(self.inbox.submit(PEER, changed)["reason"], "submission_conflict")
        self.resolver.binding = SyntheticResolver(self.provider).binding
        self.inbox.run_next()
        self.assertTrue(self.submit()["replayed"])
        self.inbox.run_next()
        self.assertEqual([root.name for root in self.root.iterdir()], [JOB])
        # An inbox restart cannot reuse an existing job directory.
        restarted = FactoryInbox(self.root, self.resolver)
        self.assertEqual(restarted.submit(PEER, self.proposal)["reason"], "submission_conflict")

    def test_status_and_results_require_fresh_authority_and_exact_correlation(self):
        self.submit()
        self.inbox.run_next()
        for peer, job_id, correlation in (("other", JOB, self.correlation),
                (PEER, JobId("missing"), self.correlation), (PEER, JOB, "foreign")):
            with self.subTest(peer=peer, job_id=job_id):
                self.assertEqual(self.inbox.read(peer, job_id, correlation, result=True)["reason"],
                                 "job_unavailable")
        self.provider.denied = frozenset({"result"})
        self.assertFalse(self.inbox.read(PEER, JOB, self.correlation, result=True)["accepted"])
        self.assertTrue(self.inbox.read(PEER, JOB, self.correlation)["accepted"])
        self.provider.expired = True
        self.assertFalse(self.inbox.read(PEER, JOB, self.correlation)["accepted"])

    def test_revocation_after_ack_stops_before_workspace_initialization(self):
        self.submit()
        self.provider.revoked = True
        self.inbox.run_next()
        self.assertFalse((self.root / JOB).exists())
        self.assertFalse(self.inbox.read(PEER, JOB, self.correlation)["accepted"])

    def test_stage_failure_does_not_expose_completed_artifact(self):
        self.submit()
        with patch("factory.runtime.local.build_archive", side_effect=OSError("synthetic failure")):
            self.inbox.run_next()
        result = self.inbox.read(PEER, JOB, self.correlation, result=True)
        self.assertEqual((result["state"], result["states"]["build"]), ("failed", "failed"))
        self.assertEqual(result["states"]["inventory"], "passed")
        self.assertNotIn("artifact", result)
        self.assertNotIn("gate_a", result)

    def test_tampered_artifact_and_missing_audit_fail_closed_on_read(self):
        self.submit()
        self.inbox.run_next()
        artifact = self.root / JOB / "queue-planner.pyz"
        artifact.write_bytes(b"tamper")
        self.assertEqual(self.inbox.read(PEER, JOB, self.correlation, result=True)["reason"],
                         "job_evidence_unavailable")
        (self.root / JOB / "audit.jsonl").unlink()
        self.assertEqual(self.inbox.read(PEER, JOB, self.correlation)["reason"], "job_evidence_unavailable")
