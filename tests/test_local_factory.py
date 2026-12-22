"""Behavior checks for local manufacturing, using a synthetic authority."""

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from factory.core.models import ProductionTier
from factory.quality.contracts import RepairPolicy
from factory.runtime.local import LocalFactory, check_package, digest
from tools.synthetic_factory import SyntheticPermission, objective


class LocalFactoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def run_job(self, *, spec=None, attempts=1, defect=False, denied=()):
        authority = SyntheticPermission(self.root, frozenset(denied))
        job = LocalFactory(authority, RepairPolicy(attempts)).run(
            spec or objective(), self.root, faulty_fixture=defect)
        report = json.loads((job / "report.json").read_text())
        rows = [json.loads(line) for line in (job / "audit.jsonl").read_text().splitlines()]
        self.assertEqual(report["audit_sha256"], digest(job / "audit.jsonl"))
        for i, row in enumerate(rows):
            if row["event"] == "assignment":
                self.assertEqual(rows[i - 1]["event"], "authorization")
                self.assertTrue(rows[i - 1]["allowed"])
                self.assertEqual(rows[i - 1]["principal"], row["principal"])
        return job, report, rows

    def test_real_artifact_and_bounded_repair(self):
        job, report, rows = self.run_job(defect=True)
        self.assertTrue(report["gate_a"])
        self.assertFalse(report["gate_b"])
        self.assertTrue(report["local_delivery_ready"])
        self.assertEqual(report["repairs"], 1)
        self.assertTrue((job / "source/.git").is_dir())
        failures = [r for r in rows if r["event"] == "task_failure"]
        self.assertEqual([(r["action"], r["error"]) for r in failures], [("test", "ProductDefect")])
        result = subprocess.check_output([sys.executable, "-I", str(job / "converter.pyz"), "25"], text=True)
        self.assertEqual(result.strip(), "77.0")
        with zipfile.ZipFile(job / "converter.pyz") as archive:
            self.assertEqual(set(archive.namelist()), {"__main__.py", "about.txt"})
        manifest = json.loads((job / "manifest.json").read_text())
        self.assertTrue(check_package(job, manifest["sha256"]))
        (job / "HANDOFF.txt").write_text("changed", encoding="utf-8")
        self.assertFalse(check_package(job, manifest["sha256"]))

    def test_zero_budget_does_not_repair(self):
        job, report, _ = self.run_job(attempts=0, defect=True)
        self.assertEqual(report["states"]["test"], "failed")
        self.assertEqual(report["repairs"], 0)
        self.assertFalse(report["gate_a"])
        self.assertFalse((job / "manifest.json").exists())

    def test_blocked_build_keeps_independent_inventory_running(self):
        job, report, rows = self.run_job(denied={"build"})
        self.assertEqual(report["states"]["build"], "blocked")
        self.assertEqual(report["states"]["inventory"], "passed")
        self.assertEqual(report["states"]["package"], "blocked")
        self.assertFalse((job / "converter.pyz").exists())
        self.assertTrue(any(r.get("action") == "build" and r.get("allowed") is False for r in rows))

    def test_gate_a_cannot_pass_when_final_evaluation_is_denied(self):
        job, report, _ = self.run_job(denied={"complete"})
        self.assertTrue((job / "manifest.json").is_file())
        self.assertEqual(report["states"]["complete"], "blocked")
        self.assertFalse(report["gate_a"])
        self.assertFalse(report["local_delivery_ready"])

    def test_repair_is_checked_separately(self):
        _, report, _ = self.run_job(denied={"repair"}, defect=True)
        self.assertEqual(report["states"]["test"], "blocked")
        self.assertEqual(report["repairs"], 0)

    def test_unknown_scaffold_and_unsupported_tiers_stop_before_source_creation(self):
        spec = objective()
        variants = [replace(spec, scaffold="missing@1")]
        variants.extend(replace(spec, project=replace(spec.project, tier=tier))
                        for tier in ProductionTier if tier != ProductionTier.MICRO)
        for variant in variants:
            with self.subTest(spec=variant):
                job, report, rows = self.run_job(spec=variant)
                self.assertFalse((job / "source").exists())
                self.assertFalse(report["gate_a"])
                self.assertTrue(any(r["event"] == "job_blocked" for r in rows))

    def test_build_failure_is_audited_and_isolated(self):
        with patch("factory.runtime.local.zipapp.create_archive", side_effect=OSError("injected build failure")):
            _, report, rows = self.run_job()
        self.assertEqual(report["states"]["build"], "failed")
        self.assertEqual(report["states"]["inventory"], "passed")
        self.assertEqual(report["states"]["package"], "blocked")
        self.assertTrue(any(r["event"] == "task_failure" and r["action"] == "build" for r in rows))

    def test_icv_source_failure_does_not_run_dependents(self):
        write = Path.write_text

        def fail_source(path, *args, **kwargs):
            if path.name == "__main__.py":
                raise OSError("injected source worker failure")
            return write(path, *args, **kwargs)

        with patch.object(Path, "write_text", fail_source):
            _, report, rows = self.run_job()
        self.assertEqual(report["states"]["generate"], "failed")
        self.assertEqual(report["states"]["build"], "blocked")
        self.assertEqual(report["states"]["inventory"], "passed")
        self.assertTrue(any(r["event"] == "task_failure" and r["action"] == "generate" for r in rows))

    def test_synthetic_authority_denies_wrong_identity_external_action_and_other_root(self):
        authority = SyntheticPermission(self.root)
        local = str(self.root / "synthetic-example")
        self.assertTrue(authority.permits("local-icv:build", "build", local))
        self.assertFalse(authority.permits("local-icv:test", "build", local))
        self.assertFalse(authority.permits("local-icv:publish", "publish", local))
        self.assertFalse(authority.permits("local-icv:build", "build", "/synthetic-outside"))
