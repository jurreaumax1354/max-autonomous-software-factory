import json
from pathlib import Path
import tempfile
import unittest

from factory.core.models import ProductionTier
from factory.quality.contracts import RepairPolicy
from factory.runtime.local import LocalFactory, digest
from factory.runtime.readiness import Component, Maturity, select_scaffold, tier_inventory
from tools.synthetic_factory import SyntheticPermission, objective


class ImplementationControlTests(unittest.TestCase):
    def test_all_tiers_are_assessed_without_ghost_candidates(self):
        self.assertEqual(tier_inventory(), {
            ProductionTier.MICRO.value: ["unit-converter@1", "queue-planner@1"],
            ProductionTier.STANDARD.value: ["progress-log@1", "progress-quest@1"],
            ProductionTier.ADVANCED.value: ["motion-lab@1", "scene-sim@1"],
            ProductionTier.CONNECTED.value: ["loopback-relay@1", "session-sync@1"],
            ProductionTier.ENTERPRISE_IMMERSIVE.value: ["pose-replay@1", "immersive-replay@1"],
        })

    def test_replacement_requires_explicit_compatible_version(self):
        micro = ProductionTier.MICRO
        inventory = {
            "demo@1": Component("1", micro, "local-python", Maturity.REPLACED),
            "demo@2": Component("2", micro, "local-python", Maturity.IMPLEMENTED),
        }
        self.assertIsNone(select_scaffold("demo@1", micro, "local-python", inventory=inventory))
        self.assertIsNone(select_scaffold("demo@2", micro, "mobile", inventory=inventory))
        self.assertEqual(select_scaffold("demo@2", micro, "local-python", inventory=inventory).version, "2")

    def test_readiness_report_records_actual_denial_and_independent_progress(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            job = LocalFactory(SyntheticPermission(root, frozenset({"build"})),
                               RepairPolicy(0)).run(objective(), root)
            inventory = json.loads((job / "implementation-control.json").read_text())
            self.assertEqual(inventory["stage_outcomes"]["build"], "blocked")
            self.assertEqual(inventory["stage_outcomes"]["inventory"], "passed")
            self.assertIn("build", inventory["blocked_or_failed_stages"])
            self.assertEqual(inventory["audit_reference"]["sha256"], digest(job / "audit.jsonl"))

    def test_changed_delivery_manifest_cannot_pass_gate_a(self):
        class AlterManifest(SyntheticPermission):
            def permits(self, principal, action, resource):
                allowed = super().permits(principal, action, resource)
                if allowed and action == "complete":
                    path = Path(resource) / "manifest.json"
                    value = json.loads(path.read_text())
                    del value["sha256"]["HANDOFF.txt"]
                    path.write_text(json.dumps(value))
                return allowed

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            job = LocalFactory(AlterManifest(root), RepairPolicy(0)).run(objective(), root)
            report = json.loads((job / "report.json").read_text())
            self.assertEqual(report["states"]["complete"], "failed")
            self.assertFalse(report["gate_a"])
            self.assertFalse(report["gate_b"])
            self.assertFalse(report["local_delivery_ready"])
            events = [json.loads(line) for line in (job / "audit.jsonl").read_text().splitlines()]
            self.assertIn("Gate A manifest changed after packaging",
                          [event.get("reason") for event in events])

    def test_denied_rebuild_does_not_leave_stale_build_pass(self):
        class DenySecondBuild(SyntheticPermission):
            build_calls = 0

            def permits(self, principal, action, resource):
                if action == "build":
                    object.__setattr__(self, "build_calls", self.build_calls + 1)
                    if self.build_calls == 2:
                        return False
                return super().permits(principal, action, resource)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            job = LocalFactory(DenySecondBuild(root), RepairPolicy(1)).run(
                objective(), root, faulty_fixture=True)
            report = json.loads((job / "report.json").read_text())
            self.assertEqual(report["repairs"], 1)
            self.assertEqual(report["states"]["build"], "blocked")
            self.assertEqual(report["states"]["test"], "blocked")
            self.assertEqual(report["states"]["inventory"], "passed")
            self.assertFalse(report["gate_a"])
