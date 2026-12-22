"""Local cross-system model and receipt tests. No external destinations."""

from dataclasses import replace
from functools import partial
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from factory.core.models import Project, ProjectId
from factory.quality.contracts import RepairPolicy
from factory.runtime.local import LocalFactory, Objective
from factory.runtime.readiness import SCAFFOLDS, select_scaffold
from tools.synthetic_factory import SyntheticPermission

from factory.runtime.sim_distribution import GateBSimDecision, SimResult
from tools.five_tier_qualification import run_product
from tools.sim_distribution_exercise import (
    OpenSslFixtureTrust, fixture_keys, invocation, submit, verifier_for,
)


@unittest.skipUnless(os.getenv("MAX_SIM_TEST_MODEL") and os.getenv("MAX_SIM_TEST_RUNNER"),
                     "compiled Portal MAX-SIM model and synthetic runner are required")
class GateBSimIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.root = Path(directory.name)
        cls.package = run_product(cls.root, "queue-planner@1")
        cls.private, cls.public = fixture_keys(cls.root)
        cls.script, cls.model = (Path(os.environ[name]) for name in
                                 ("MAX_SIM_TEST_RUNNER", "MAX_SIM_TEST_MODEL"))

    def attempt(self, workspace=None):
        return verifier_for(workspace or self.package, "queue-planner.pyz", OpenSslFixtureTrust(self.public))

    def call(self, request, *, timeout=8, key=None):
        return submit(self.script, self.model, key or self.private, request, timeout=timeout)

    def signed(self, body):
        file = self.root / "to-sign"
        file.write_bytes(body)
        return subprocess.check_output(["openssl", "pkeyutl", "-sign", "-inkey", str(self.private),
                                        "-rawin", "-in", str(file)], timeout=5)

    def test_supported_outcomes_and_recovery_have_distinct_dispositions(self):
        expected = {
            "publish": (SimResult.PASSED, "published"),
            "accept": (SimResult.BLOCKED, "accepted"),
            "reject": (SimResult.FAILED, "rejected"),
            "publication-failure": (SimResult.FAILED, "accepted"),
            "rollback": (SimResult.FAILED, "rollback"),
        }
        for scenario, (result, state) in expected.items():
            with self.subTest(scenario=scenario):
                verifier = self.attempt()
                evidence = self.call(invocation(verifier, scenario))
                self.assertIsInstance(evidence, tuple, evidence)
                verdict = verifier.evaluate(*evidence)
                self.assertEqual((verdict.result, verdict.status, verdict.environment),
                                 (result, state, "SIMULATED"))
                self.assertEqual(len(set(verdict.event_ids)), len(verdict.event_ids))
        retry = self.attempt()
        self.assertEqual(retry.evaluate(*self.call(invocation(retry, "publish"))).result, SimResult.PASSED)

    def test_malformed_missing_and_modified_packages_denied_by_destination(self):
        for case in ("artifact", "product", "version", "target", "manifest", "auth"):
            with self.subTest(case=case):
                verifier = self.attempt()
                payload = invocation(verifier, "publish")
                request = payload["request"]
                if case == "artifact":
                    request["files"]["queue-planner.pyz"] = "AAAA"
                elif case == "manifest":
                    request.pop("manifest")
                elif case == "auth":
                    payload["grant"]["maxSpendUSD"] = 1
                else:
                    field = {"product":"product_id", "version":"release_candidate", "target":"platform"}[case]
                    request["scope"][field] = "other"
                self.assertEqual(self.call(payload).result, SimResult.BLOCKED)

    def test_no_receipt_replay_across_attempts_or_duplicate_consumption(self):
        verifier = self.attempt()
        evidence = self.call(invocation(verifier, "publish"))
        self.assertEqual(self.attempt().evaluate(*evidence).reason, "receipt_binding_mismatch")
        self.assertEqual(verifier.evaluate(*evidence).result, SimResult.PASSED)
        self.assertEqual(verifier.evaluate(*evidence).reason, "receipt_replayed")

    def test_signature_identity_age_and_environment_checked_independently(self):
        verifier = self.attempt()
        body, signature = self.call(invocation(verifier, "publish"))
        self.assertEqual(verifier.evaluate(body + b" ", signature).reason, "untrusted_receipt")
        with TemporaryDirectory() as directory:
            other, _ = fixture_keys(Path(directory))
            self.assertEqual(verifier.evaluate(*self.call(invocation(verifier, "publish"), key=other)).reason,
                             "untrusted_receipt")
        for field, value, reason in (
            ("observed_at", "2022-01-01T00:00:00Z", "stale_receipt"),
            ("issuer", "unknown", "receipt_binding_mismatch"),
            ("scope", {**json.loads(body)["scope"], "destination": "max-sim:foreign"},
             "receipt_binding_mismatch"),
            ("environment", "REAL_DESTINATION", "receipt_binding_mismatch"),
            ("manifest_sha256", "0"*64, "receipt_binding_mismatch"),
        ):
            with self.subTest(field=field):
                tamper = {**json.loads(body), field: value}
                modified = json.dumps(tamper).encode()
                self.assertEqual(verifier.evaluate(modified, self.signed(modified)).reason, reason)

    def test_changed_manifest_and_submission_timeout_fail_closed(self):
        with TemporaryDirectory() as directory:
            package = Path(directory) / "copy"
            shutil.copytree(self.package, package)
            verifier = self.attempt(package)
            payload = invocation(verifier, "publish")
            evidence = self.call(payload)
            with (package / "manifest.json").open("a") as manifest:
                manifest.write(" ")
            self.assertEqual(verifier.evaluate(*evidence).reason, "package_or_manifest_changed")
            timeout = self.call(payload, timeout=0.00001)
            self.assertIsInstance(timeout, GateBSimDecision)
            self.assertEqual((timeout.result, timeout.reason), (SimResult.BLOCKED, "submission_timeout"))

    def test_second_registered_target_uses_same_destination_model(self):
        with TemporaryDirectory() as directory:
            package = Path(directory) / "copy"
            shutil.copytree(self.package, package)
            manifest_path = package / "manifest.json"
            manifest = json.loads(manifest_path.read_text())
            manifest["target"] = "local-desktop"
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaises(ValueError):
                self.attempt(package)  # A target edit cannot inherit acceptance.
            key = "queue-planner@1"
            desktop = replace(SCAFFOLDS[key], target="local-desktop")
            spec = Objective(Project(ProjectId("queue-planner"), "Queue Planner", desktop.tier),
                             key, desktop.target)
            root = Path(directory)
            with patch("factory.runtime.local.select_scaffold",
                       partial(select_scaffold, inventory={key: desktop})):
                package = LocalFactory(SyntheticPermission(root), RepairPolicy(0)).run(spec, root)
            attempt = self.attempt(package)
            evidence = self.call(invocation(attempt, "publish"))
            self.assertEqual(attempt.evaluate(*evidence).result, SimResult.PASSED)

    def test_destination_failure_does_not_open_gate_on_malformed_receipt(self):
        attempt = self.attempt()
        body = b"{broken"
        self.assertEqual(attempt.evaluate(body, self.signed(body)).result, SimResult.BLOCKED)
        payload = invocation(attempt, "publish")
        payload["grant"]["end"] = "2022-01-01T00:00:00Z"
        self.assertEqual(self.call(payload).reason, "simulation_receipt_unavailable")
