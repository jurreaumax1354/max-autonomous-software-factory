"""Only synthetic observations; these tests never open a provider connection."""

from dataclasses import replace
from datetime import timedelta
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from factory.runtime.authorization import AuthorizationRequest, check_provider
from tools.governor_bridge import (
    ACTION, JOB, PEER, PROVIDER, SCOPE, SyntheticBridge, exercise, fingerprint,
)


class BridgeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.request = AuthorizationRequest(JOB, SCOPE.project_id, PEER, PEER, "submit",
                                            str(self.root / JOB))

    def check(self, bridge, request=None):
        return check_provider(bridge, PROVIDER, request or self.request).allowed

    def altered(self, edit, *, repin=True):
        bridge = SyntheticBridge(self.root)
        original = bridge._snapshot

        def snapshot(request, challenge):
            decision, proof, pin = original(request, challenge)
            edit(proof)
            return decision, proof, fingerprint(proof) if repin else pin

        bridge._snapshot = snapshot
        return bridge

    def test_complete_job_and_correlated_redacted_trace(self):
        envelope = exercise(SyntheticBridge(self.root))
        trace = envelope["trace"]
        self.assertEqual(fingerprint(trace), envelope["sha256"])
        self.assertEqual(trace["classification"], "SYNTHETIC_ONLY")
        self.assertNotIn(str(self.root), json.dumps(trace))
        self.assertTrue(trace["result_accepted"])
        self.assertTrue(trace["manifest"]["sha256"])
        decisions = {event["decision"]: event for event in trace["checks"]}
        self.assertEqual(len(decisions), len(trace["checks"]))
        for row in trace["factory_events"]:
            if "decision_id" in row:
                event = decisions[row["decision_id"]]
                self.assertEqual(event["audit"], row["evidence_reference"])
                self.assertEqual(event["evidence_sha256"], fingerprint(event["observation"]))
        phases = [row["phase"] for row in trace["factory_events"]
                  if row["event"] == "icv_authorization" and row["allowed"]]
        self.assertEqual(phases, ["dispatch", "accept"])

    def test_missing_or_changed_claims_even_with_matching_digest(self):
        for field in ("issuer", "principal", "caller", "job", "product", "product_version",
                      "repository", "revision", "project", "tier", "targets", "actions",
                      "assignment", "limits", "authority", "request_sha256", "correlation_id",
                      "audience", "environment", "revocation_reference", "grant_reference"):
            with self.subTest(field=field):
                self.assertFalse(self.check(self.altered(lambda p: p["scope"].pop(field))))
                self.assertFalse(self.check(self.altered(
                    lambda p: p["scope"].update({field: "different"}))))

    def test_scope_expansion_and_identity_substitution(self):
        for change in (
            lambda s: s["targets"].append("external"),
            lambda s: s["actions"].update(publish=PEER),
            lambda s: s["actions"].update(build=PEER),
            lambda s: s["assignment"].update(icv_id="another"),
            lambda s: s["assignment"].update(assignment_id="another"),
            lambda s: s["limits"].update(max_spend_usd=1),
            lambda s: s["limits"].update(max_spend_usd=False),
            lambda s: s["limits"].update(icv_timeout_seconds=3),
            lambda s: s["authority"].extend(["AUTH-3", "AUTH-4"]),
        ):
            with self.subTest(change=change):
                self.assertFalse(self.check(self.altered(lambda p: change(p["scope"]))))
        for action in ("provision", "spend", "credentials", "publish", "deploy", "simulate"):
            self.assertFalse(self.check(SyntheticBridge(self.root), replace(self.request, action=action)))
        for key in ("principal", "executor", "resource", "project_id", "job_id"):
            self.assertFalse(self.check(SyntheticBridge(self.root), replace(self.request, **{key: "other"})))

    def test_stale_unknown_and_inconsistent_evidence(self):
        for key in ("decision", "audit", "source_audit", "revocation", "challenge", "provider"):
            with self.subTest(key=key):
                self.assertFalse(self.check(self.altered(lambda p: p.update({key: "unknown"}))))
        self.assertFalse(self.check(self.altered(lambda p: p.update(observed="2000-01-01T00:00:00+00:00"))))
        bridge = self.altered(lambda p: p.update(
            observed=(bridge.issued + timedelta(seconds=1)).isoformat()))
        bridge.issued -= timedelta(seconds=30)
        self.assertFalse(self.check(bridge))
        self.assertEqual(bridge.events[0]["reason"], "stale")
        self.assertFalse(self.check(self.altered(
            lambda p: p.update(audit="altered"), repin=False)))
        for field in ("expired", "revoked"):
            bridge = SyntheticBridge(self.root)
            setattr(bridge.source, field, True)
            self.assertFalse(self.check(bridge))

    def test_replay_within_attempt_and_across_restart(self):
        bridge = SyntheticBridge(self.root)
        first = bridge._snapshot(self.request, bridge.attempt + ":1")
        with patch.object(bridge, "_snapshot", return_value=first):
            self.assertTrue(self.check(bridge))
            self.assertFalse(self.check(bridge))
        other = SyntheticBridge(self.root)
        other.issued, other.expiry = bridge.issued, bridge.expiry
        with patch.object(other, "_snapshot", return_value=first):
            self.assertFalse(self.check(other))

    def test_binding_missing_boolean_timeout_and_uncertain_provider(self):
        self.assertFalse(self.check(None))
        for error in (TimeoutError, OSError, InterruptedError):
            bridge = SyntheticBridge(self.root)
            with patch.object(bridge.source, "decide", side_effect=error):
                self.assertFalse(self.check(bridge))
            self.assertFalse(self.check(bridge))  # no resume after uncertainty
        bridge = SyntheticBridge(self.root)
        with patch.object(bridge.source, "decide", return_value=True):
            self.assertFalse(self.check(bridge))

    def test_withdrawal_blocks_start_execution_acceptance_and_packaging(self):
        for action, occurrence in (("start", 1), ("build", 1), (ACTION, 2), ("package", 1)):
            with self.subTest(action=action), TemporaryDirectory() as directory:
                bridge = SyntheticBridge(Path(directory))
                original = bridge.source.decide
                count = 0

                def withdraw(request):
                    nonlocal count
                    if request.action == action:
                        count += 1
                        if count == occurrence:
                            bridge.source.revoked = True
                    return original(request)

                with patch.object(bridge.source, "decide", side_effect=withdraw):
                    trace = exercise(bridge)["trace"]
                self.assertTrue(trace["acknowledged"])
                self.assertFalse(trace["result_accepted"])
                self.assertTrue(any(e["action"] == action and e["reason"] == "revoked"
                                    for e in trace["checks"]))
                root = bridge.root / JOB
                self.assertFalse((root / "manifest.json").exists())
                if action == "start":
                    self.assertFalse(root.exists())
                else:
                    self.assertFalse(json.loads((root / "report.json").read_text())["gate_a"])
                if action == ACTION:
                    events = trace["factory_events"]
                    self.assertTrue(any(e.get("phase") == "dispatch" and e["allowed"]
                                        for e in events))
                    self.assertTrue(any(e.get("phase") == "accept" and e.get("allowed") is False
                                        for e in events))
                    self.assertTrue(any(e.get("phase") == "accept" and e["event"] == "icv_failure"
                                        for e in events))
                    self.assertFalse(any(e["event"] == "icv_result" for e in events))
