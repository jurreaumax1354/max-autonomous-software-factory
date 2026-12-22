"""Factory boundary behavior only. No operational provider is exercised."""

from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest
from uuid import uuid4

from factory.core.models import JobId
from factory.quality.contracts import RepairPolicy
from factory.runtime.authorization import ProviderDecision
from factory.runtime.acceptance import LocalFence
from factory.runtime.local import LocalFactory
from tools.synthetic_factory import SyntheticPermission, objective


class ScriptedConnector:
    """Controlled connector responses for boundary validation, not a provider."""

    def __init__(self, changes):
        self.acceptance_fence = LocalFence()  # local scripted fixture only
        self.calls = []
        self.changes = changes

    def decide(self, request):
        self.calls.append(request)
        now = datetime.now(timezone.utc)
        response = ProviderDecision(
            request, "fixture-connector", f"decision-{len(self.calls)}", "audit:event",
            "allow", True, False, now - timedelta(minutes=1),
            now + timedelta(minutes=1), True, 0,
        )
        return self.changes(response)


class ProviderBoundaryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def run_boundary(self, connector):
        job_id = JobId("synthetic-" + uuid4().hex)
        directory = LocalFactory(
            None, RepairPolicy(0), provider=connector, provider_id="fixture-connector",
        ).run(objective(), self.root, job_id=job_id)
        rows = [json.loads(line) for line in (directory / "audit.jsonl").read_text().splitlines()]
        report = json.loads((directory / "report.json").read_text())
        self.assertFalse(report["operational_authorization_verified"])
        return directory, rows, report

    def test_explicit_connector_receives_scope_and_audit_references(self):
        connector = ScriptedConnector(lambda value: value)
        directory, rows, report = self.run_boundary(connector)
        self.assertTrue(report["gate_a"])
        self.assertTrue(connector.calls)
        for request, row in zip(connector.calls, (r for r in rows if r["event"] == "authorization"), strict=True):
            self.assertEqual(request.job_id, directory.name)
            self.assertEqual(request.project_id, objective().project.id)
            self.assertEqual(request.resource, str(directory))
            self.assertEqual(request.executor, row["principal"])
            self.assertEqual(request.action, row["action"])
            self.assertEqual(row["provider_id"], "fixture-connector")
            self.assertEqual(row["evidence_reference"], "audit:event")

    def test_denied_action_has_evidence_and_independent_work_continues(self):
        connector = ScriptedConnector(lambda value: replace(value, outcome="deny")
                                      if value.request.action == "build" else value)
        directory, rows, report = self.run_boundary(connector)
        self.assertFalse((directory / "converter.pyz").exists())
        self.assertEqual(report["states"]["build"], "blocked")
        self.assertEqual(report["states"]["inventory"], "passed")
        row = next(r for r in rows if r.get("reason") == "provider_denied")
        self.assertFalse(row["allowed"])
        self.assertEqual(row["action"], "build")
        self.assertEqual(row["evidence_reference"], "audit:event")
        self.assertTrue(row["decision_id"])

    def test_expired_revoked_unsafe_and_mismatched_decisions_block_before_init(self):
        for mutate, reason in (
            (lambda d: replace(d, expires_at=d.effective_at), "outside_validity_window"),
            (lambda d: replace(d, revoked=True), "invalid_or_nonlocal_grant"),
            (lambda d: replace(d, local_only=False), "invalid_or_nonlocal_grant"),
            (lambda d: replace(d, max_spend_usd=1), "invalid_or_nonlocal_grant"),
            (lambda d: replace(d, evidence_reference=""), "invalid_provider_evidence"),
            (lambda d: replace(d, provider_id="different"), "invalid_provider_evidence"),
            (lambda d: replace(d, version=2), "invalid_provider_evidence"),
            (lambda d: replace(d, request=replace(d.request, action="publish")), "scope_mismatch"),
            (lambda d: replace(d, request=replace(d.request, executor="different")), "scope_mismatch"),
            (lambda d: replace(d, request=replace(d.request, resource="/other")), "scope_mismatch"),
        ):
            with self.subTest(reason=reason):
                directory, rows, report = self.run_boundary(ScriptedConnector(mutate))
                self.assertFalse((directory / "source").exists())
                self.assertEqual(report["states"]["initialize"], "blocked")
                self.assertTrue(any(row.get("reason") == reason and not row["allowed"] for row in rows))

    def test_product_approval_and_incomplete_grants_are_not_job_decisions(self):
        for result in (True, None, {"factory_authorized": True}):
            with self.subTest(result=result):
                directory, rows, report = self.run_boundary(ScriptedConnector(lambda _: result))
                self.assertFalse((directory / "source").exists())
                self.assertFalse(report["gate_a"])
                self.assertTrue(any(row.get("reason") == "invalid_provider_evidence"
                                    and not row["allowed"] for row in rows))

    def test_job_project_and_principal_must_match_before_initialization(self):
        for field in ("job_id", "project_id", "principal"):
            with self.subTest(field=field):
                def substitute(decision):
                    request = replace(decision.request, **{field: "other"})
                    return replace(decision, request=request)

                directory, rows, report = self.run_boundary(ScriptedConnector(substitute))
                self.assertFalse((directory / "source").exists())
                self.assertEqual(report["states"]["initialize"], "blocked")
                self.assertTrue(any(row.get("reason") == "scope_mismatch"
                                    and not row["allowed"] for row in rows))

    def test_connector_deadline_failure_is_not_permission(self):
        def timeout(_):
            raise TimeoutError("synthetic decision deadline")

        directory, rows, report = self.run_boundary(ScriptedConnector(timeout))
        self.assertFalse((directory / "source").exists())
        self.assertFalse(report["gate_a"])
        self.assertTrue(any(row.get("reason") == "provider_unavailable"
                            and not row["allowed"] for row in rows))

    def test_unavailable_connector_fails_closed_without_fixture_fallback(self):
        def unavailable(_):
            raise OSError("fixture connector unavailable")

        connector = ScriptedConnector(unavailable)
        directory, rows, report = self.run_boundary(connector)
        self.assertFalse((directory / "source").exists())
        self.assertFalse(report["gate_a"])
        self.assertTrue(any(row.get("reason") == "provider_unavailable" for row in rows))
        with self.assertRaises(ValueError):
            LocalFactory(SyntheticPermission(self.root), RepairPolicy(0),
                         provider=connector, provider_id="fixture-connector")
        with self.assertRaises(ValueError):
            LocalFactory(None, RepairPolicy(0))
