"""Run actual artifacts through the common local pipeline for each tier."""
import json
from pathlib import Path
import tempfile
import unittest

from factory.core.models import Project, ProjectId, ProductionTier
from factory.quality.contracts import RepairPolicy
from factory.runtime.local import LocalFactory, Objective, check_package
from factory.runtime.readiness import SCAFFOLDS
from factory.runtime.scaffolds import PROGRAMS
from tools.synthetic_factory import SyntheticPermission


class TierScaffoldsTests(unittest.TestCase):
    def test_every_catalog_entry_builds_tests_and_packages_with_the_fixture(self):
        self.assertEqual(set(SCAFFOLDS), set(PROGRAMS))
        self.assertEqual({component.tier for component in SCAFFOLDS.values()}, set(ProductionTier))
        for key, component in SCAFFOLDS.items():
            with self.subTest(scaffold=key), tempfile.TemporaryDirectory() as scratch:
                root = Path(scratch)
                objective = Objective(Project(ProjectId("fixture"), key, component.tier), key)
                job = LocalFactory(SyntheticPermission(root), RepairPolicy(0)).run(objective, root)
                report = json.loads((job / "report.json").read_text())
                self.assertTrue(report["gate_a"], report)
                self.assertFalse(report["gate_b"])
                self.assertFalse(report["operational_authorization_verified"])
                manifest = json.loads((job / "manifest.json").read_text())
                self.assertIn(PROGRAMS[key].archive, manifest["sha256"])
                self.assertTrue(check_package(job, manifest["sha256"]))
                control = json.loads((job / "implementation-control.json").read_text())
                self.assertTrue(control["qualification_evidence"]["local_product_qualified"])
                self.assertEqual(control["components"][key]["declared_maturity"], "IMPLEMENTED")
                self.assertFalse((job / "progress.sqlite3").exists())

    def test_job_audit_reference_detects_modified_bytes(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            objective = Objective(Project(ProjectId("audit-fixture"), "Audit fixture", ProductionTier.MICRO))
            job = LocalFactory(SyntheticPermission(root), RepairPolicy(0)).run(objective, root)
            control = json.loads((job / "implementation-control.json").read_text())
            audit = control["qualification_evidence"]["audit_reference"]
            self.assertTrue(check_package(job, {audit["path"]: audit["sha256"]}))
            with (job / audit["path"]).open("a", encoding="utf-8") as stream:
                stream.write('{"event":"unverified"}\n')
            self.assertFalse(check_package(job, {audit["path"]: audit["sha256"]}))
