"""Synthetic only: exercise the Factory host, never a Portal service binding."""

from dataclasses import replace
from datetime import datetime, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import unittest
from unittest.mock import patch

from factory.runtime import icv_inspection as icv
from factory.runtime.bemax_interop import FactoryInbox
from tools.bemax_factory_fixture import (
    JOB, PEER, SCOPE, SyntheticProvider, SyntheticResolver, fixture_inspection, prepared,
)


class InspectionTests(unittest.TestCase):
    def setUp(self):
        self.inspection = fixture_inspection()
        self.lease = self.inspection.resolve(SCOPE.icv_id, SCOPE.assignment_id)
        self.provider = SyntheticProvider(Path("/unused"), inspect_archive=True)

    def host(self, inspection=None):
        home = TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.root = Path(home.name)
        self.provider.root = self.root
        self.inbox = FactoryInbox(self.root, SyntheticResolver(self.provider),
                                  inspection=inspection or self.inspection)

    def read(self, result=True):
        return self.inbox.read(PEER, JOB, prepared()["correlation_id"], result=result)

    def run_job(self):
        self.assertTrue(self.inbox.submit(PEER, prepared())["accepted"])
        self.inbox.run_next()
        return [json.loads(line) for line in (self.root / JOB / "audit.jsonl").read_text().splitlines()]

    def blocked(self):
        rows = self.run_job()
        failures = [r for r in rows if r["event"] == "icv_failure"]
        self.assertEqual(len(failures), 1)
        self.assertEqual(failures[0]["job"], JOB)
        self.assertEqual(failures[0]["assignment"]["assignment_id"], SCOPE.assignment_id)
        self.assertFalse(any(r["event"] == "icv_result" for r in rows))
        self.assertFalse((self.root / JOB / "manifest.json").exists())
        self.assertFalse(json.loads((self.root / JOB / "report.json").read_text())["gate_a"])
        return failures[0]

    def test_identity_assignment_permission_and_environment_denials(self):
        lease = self.lease
        cases = {
            "unknown identity": replace(self.inspection, expected=replace(SCOPE, icv_id="unknown")),
            "missing assignment": replace(self.inspection, resolve=lambda *_: None),
        }
        invalid = {
            "expired": replace(lease, expires_at=datetime.now(timezone.utc)),
            "other job": replace(lease, task=replace(lease.task, job_id="other")),
            "scope expansion": replace(lease, task=replace(lease.task, instructions="publish")),
            "environment": replace(lease, environment="production"),
            "assignment revoked": replace(lease, assignment_status="revoked"),
        }
        for status in ("inactive", "disabled", "suspended", "revoked", "archived"):
            invalid[status] = replace(lease, identity_status=status)
        for key in ("project_id", "workflow_id", "assignment_id", "step_id", "icv_id", "capability"):
            invalid[key] = replace(lease, assignment=replace(SCOPE, **{key: "another"}))
        for name, value in invalid.items():
            cases[name] = replace(self.inspection, resolve=lambda *_, v=value: v)
        for name, inspection in cases.items():
            with self.subTest(case=name), patch.object(icv, "_inspect") as execute:
                self.host(inspection)
                self.assertEqual(self.blocked()["phase"], "dispatch")
                execute.assert_not_called()

    def test_beemax_cannot_assign_or_supply_a_missing_or_invalid_grant(self):
        self.host()
        for change in ({"icv_assignments": [SCOPE.assignment_id]}, {"grant_reference": "invalid"},
                       {"grant_reference": ""}):
            with self.assertLogs("factory.runtime.bemax_interop") as log:
                self.assertFalse(self.inbox.submit(PEER, {**prepared(), **change})["accepted"])
            self.assertIn(PEER, log.output[0])
        self.assertFalse(self.inbox.jobs)

    def test_factory_cannot_dispatch_using_only_its_own_permissions(self):
        self.host()
        self.provider.inspect_archive = False
        with patch.object(icv, "_inspect") as execute:
            self.assertEqual(self.blocked()["phase"], "dispatch")
            execute.assert_not_called()

    def test_revocation_before_result_acceptance(self):
        self.host()
        original = icv._inspect

        def revoke(header, data):
            self.provider.revoked = True
            return original(header, data)

        with patch.object(icv, "_inspect", revoke):
            self.assertEqual(self.blocked()["phase"], "accept")
        self.assertFalse(self.read()["accepted"])

    def test_elapsed_subprocess_timeout(self):
        self.host()
        run = subprocess.run

        def deadline(args, **kwargs):
            if any(str(arg).endswith("synthetic_inspector.py") for arg in args):
                self.assertEqual(kwargs["timeout"], 2)
                kwargs["timeout"] = 0
            return run(args, **kwargs)

        with patch.object(subprocess, "run", deadline):
            self.assertEqual(self.blocked()["error"], "TimeoutExpired")

    def test_lease_withdrawn_during_execution(self):
        leases = iter([self.lease, None])
        self.host(replace(self.inspection, resolve=lambda *_: next(leases)))
        self.assertEqual(self.blocked()["phase"], "accept")

    def test_timeout_partial_execution_and_substituted_provenance(self):
        original = icv._inspect
        for error in (TimeoutError(), RuntimeError(), lambda h, d: {**original(h, d), "icv_id": "other"},
                      lambda h, d: {**original(h, d), "sha256": "0" * 64}):
            with self.subTest(error=error), patch.object(icv, "_inspect", side_effect=error):
                self.host()
                self.assertEqual(self.blocked()["phase"], "accept" if callable(error) else "execute")

    def test_exact_result_replay_and_unauthorized_read(self):
        self.host()
        rows = self.run_job()
        self.assertTrue(self.inbox.submit(PEER, prepared())["replayed"])
        self.inbox.run_next()
        self.assertNotIn("icv_events", self.read(False))
        result = self.read()
        self.assertEqual(result["icv_events"], [r for r in rows if r["event"].startswith("icv_")])
        before, dispatch, after, accepted = result["icv_events"]
        self.assertTrue(before["allowed"] and after["allowed"])
        self.assertEqual(dispatch["assignment"]["icv_id"], icv.IDENTITY)
        self.assertEqual(accepted["result"]["sha256"], result["artifact"]["sha256"])
        self.provider.denied = frozenset({"result"})
        with self.assertLogs("factory.runtime.bemax_interop") as log:
            self.assertFalse(self.read()["accepted"])
        self.assertIn(JOB, log.output[0])

    def test_changed_artifact_or_audit_cannot_be_read_back(self):
        self.host()
        self.run_job()
        result = self.read()
        for key in ("artifact", "audit"):
            path = self.root / JOB / result[key]["path"]
            original = path.read_bytes()
            path.write_bytes(original + b"!")
            self.assertFalse(self.read()["accepted"])
            path.write_bytes(original)
