"""Offline diagnostics, not owner attestations or operational provider tests."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import unittest

from factory.runtime.sim_distribution import strict_json
from tools.connection_readiness import PROFILE, review


class ConnectionReadinessTests(unittest.TestCase):
    def setUp(self):
        self.profile = strict_json(PROFILE.read_bytes())
        for group, pins in self.profile.items():
            if isinstance(pins, dict):
                for name in pins:
                    pins[name] = f"example:{group}:{name}"
        self.profile["beemax"]["audience"] = self.profile["factory"]["endpoint"]
        future = (datetime.now(timezone.utc) + timedelta(minutes=1)).isoformat()
        self.observation = {
            "observed": deepcopy(self.profile), "authenticated": True, "isolated": False,
            "identity_active": True, "assignment_running": True, "grant_revoked": False,
            "key_revoked": False, "transport_ok": True, "readback_ok": True,
            "custody_complete": True, "grant_expires_at": future, "lease_expires_at": future,
        }

    def gaps(self):
        report = review(self.profile, self.observation)
        self.assertEqual(report["activation"], "DISABLED")
        self.assertEqual(report["operational_verification"], "NOT_PERFORMED")
        return report["discrepancies"]

    def test_checked_in_profile_has_no_binding_or_approval(self):
        profile = strict_json(PROFILE.read_bytes())
        report = review(profile)
        self.assertIn("missing:observation", report["discrepancies"])
        for group, refs in profile.items():
            if isinstance(refs, dict):
                for name in refs:
                    self.assertIn(f"missing:{group}.{name}", report["discrepancies"])

    def test_matching_records_cannot_activate(self):
        self.assertEqual(self.gaps(), [])

    def test_missing_provider_assignment_anchor_or_custody(self):
        for group, key in (("governor", "binding"), ("icvs", "assignment"), ("sim", "trust_anchor"),
                           ("portal", "approval"), ("factory", "audit_store"), ("sim", "receipt_store"),
                           ("beemax", "result_store"), ("factory", "replay_store")):
            with self.subTest(field=key):
                saved = self.profile[group][key]
                self.profile[group][key] = None
                self.assertIn(f"missing:{group}.{key}", self.gaps())
                self.profile[group][key] = saved

    def test_foreign_identity_transport_scope_and_untrusted_receipt(self):
        for group, key in (("governor", "provider"), ("beemax", "caller"), ("icvs", "capability"),
                           ("icvs", "assignment"), ("portal", "environment_id"), ("sim", "issuer"),
                           ("sim", "trust_anchor"), ("governor", "job"), ("governor", "repository"),
                           ("governor", "action"), ("beemax", "transport"), ("factory", "endpoint")):
            with self.subTest(field=key):
                pins = self.observation["observed"][group]
                pins[key] = "unapproved"
                self.assertEqual(self.gaps(), [f"mismatch:{group}.{key}"])
                pins[key] = self.profile[group][key]

    def test_revocation_transport_readback_and_emergency_stop_override_matches(self):
        for field in ("identity_active", "grant_revoked", "key_revoked", "authenticated", "isolated",
                      "assignment_running", "transport_ok", "readback_ok", "custody_complete"):
            with self.subTest(field=field):
                saved = self.observation[field]
                self.observation[field] = not saved
                self.assertEqual(self.gaps(), [f"unsafe:{field}"])
                self.observation[field] = saved

    def test_expired_lease_grant_and_unknown_time(self):
        self.observation.update(grant_expires_at="2001-01-01T00:00:00Z", lease_expires_at="2099-01-01")
        self.assertEqual(len(self.gaps()), 2)
        self.observation["grant_expires_at"] = None
        self.assertIn("invalid:grant_expires_at", self.gaps())

    def test_fixture_pins_cannot_be_promoted_by_agreement(self):
        for group, key, value in (("sim", "issuer", "sim-fixture-worker"),
                                  ("sim", "destination", "max-sim:local-distribution"),
                                  ("icvs", "identity", "synthetic-icv-inspector"),
                                  ("beemax", "caller", "synthetic-beemax"),
                                  ("governor", "provider", "synthetic-factory-provider")):
            self.profile[group][key] = self.observation["observed"][group][key] = value
            self.assertIn(f"unsafe:{group}.{key}", self.gaps())

    def test_controls_and_unknown_fields_are_not_overridable(self):
        for edits in ({"enabled": True}, {"enabled": 0}, {"version": True}, {"environment": "production"},
                      {"external_distribution": True}, {"max_spend_usd": 1}, {"extra": "unsupported"}):
            with self.subTest(edits=edits), self.assertRaises(ValueError):
                review({**self.profile, **edits})
        del self.observation["isolated"]
        with self.assertRaises(ValueError):
            self.gaps()
