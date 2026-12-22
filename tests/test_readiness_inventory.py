import unittest

from factory.core.models import ProductionTier
from factory.runtime.readiness import (
    Component, Maturity, component_inventory, readiness_evidence, select_scaffold,
)


class ReadinessInventoryTests(unittest.TestCase):
    def test_report_identifies_only_executable_explicit_compatible_replacements(self):
        tier = ProductionTier.MICRO
        catalog = {
            "demo@1": Component("1", tier, "python", Maturity.REPLACED),
            "demo@2": Component("2", tier, "python", Maturity.TESTED,
                                ("python>=3.11",), ("demo@1",)),
            "demo@3": Component("3", tier, "python", Maturity.SCAFFOLDED,
                                replaces=("demo@1",)),
            "demo@4": Component("4", tier, "other", Maturity.IMPLEMENTED,
                                replaces=("demo@1",)),
            "unrelated@5": Component("5", tier, "python", Maturity.IMPLEMENTED),
        }
        report = component_inventory(inventory=catalog)
        old = report["demo@1"]
        self.assertFalse(old["scaffold_available"])
        self.assertEqual(old["compatible_replacement_candidates"], ["demo@2"])
        self.assertEqual(report["demo@2"]["dependencies"], ["python>=3.11"])
        self.assertIsNone(select_scaffold("demo@1", tier, "python", inventory=catalog))
        self.assertEqual(select_scaffold("demo@2", tier, "python", inventory=catalog),
                         catalog["demo@2"])

    def test_qualification_evidence_requires_passed_completion_and_typed_gate(self):
        for stage, gate, qualified in (
            ("passed", True, True), ("passed", False, False),
            ("failed", True, False), ("blocked", True, False),
            ("passed", 1, False),
        ):
            with self.subTest(stage=stage, gate=gate):
                evidence = readiness_evidence(
                    "demo@2", {"complete": stage}, "a" * 64, gate_a=gate,
                )
                self.assertIs(evidence["local_product_qualified"], qualified)
                self.assertEqual(evidence["audit_reference"]["sha256"], "a" * 64)

        with self.assertRaises(ValueError):
            readiness_evidence("demo@2", {"complete": "passed"}, "not-a-digest", gate_a=True)
