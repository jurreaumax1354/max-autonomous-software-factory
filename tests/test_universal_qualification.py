"""Synthetic U06 qualification with real destination runners and separate custody pins."""
from concurrent.futures import CancelledError
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from factory.quality.provenance import compare, compliance, supply
from factory.quality.universal import NATIVE, gates, lifecycle, performance, register_adapter, review
from factory.runtime import android_profile as android, qualification as uq
from factory.runtime.execution_plan import discover
from factory.runtime.local import digest
from factory.runtime.product_intake import register
from factory.runtime.source_snapshot import inspect_with_contents
from tools import android_production, ios_production, web_production
from tools.bemax_factory_fixture import SyntheticProvider
import test_web_production as web
import test_ios_production as apple
import test_android_production as mobile


class PolicyTests(unittest.TestCase):
    def test_game_requires_human_and_distinct_runtime(self):
        product = dict(product_type="game", tier="advanced")
        checks = gates(product, "MAX RENDER", "web", profiles=["multiplayer"])
        self.assertTrue({"human_playability", "rendering", "gpu", "latency", "engine_runtime"} <= checks.keys())
        self.assertNotIn("installation", checks)
        self.assertFalse(lifecycle(product, checks, True, True)["runtime_smoke"])
        checks.update(browser="LOCAL_PASS", ui="LOCAL_PASS", runtime_health="LOCAL_PASS")
        stages = lifecycle(product, checks, True, True)
        self.assertTrue(stages["interactive"])
        self.assertFalse(stages["playability"])
        self.assertFalse(stages["authorized_delivery"])
        self.assertFalse(lifecycle(product, checks, True, False)["interactive"])

    def test_profiles_and_native_registration(self):
        registry = {}
        for name in NATIVE:
            register_adapter(registry, name, "1.0.0", ["desktop"], ["fixture"])
            self.assertEqual(registry[name, "1.0.0"]["maturity"], "PLANNED")
        with self.assertRaises(ValueError):
            register_adapter(registry, name, "1.0.0", ["web"], ["replace"])
        checks = gates(dict(product_type="game", tier="enterprise_immersive"), "MVE", "desktop")
        self.assertTrue({"comfort", "simulation_validity", "installation"} <= checks.keys())

    def test_no_implicit_performance_pass(self):
        result = performance({"fps": 60, "cpu_pct": 50, "gpu_pct": 40}, {"fps": 59, "cpu_pct": 49})
        self.assertEqual(result["results"], {"fps": "FAIL", "cpu_pct": "PASS", "gpu_pct": "NOT_VERIFIED"})
        for bad in (-1, False, float("nan"), 101):
            with self.assertRaises(ValueError):
                performance({"cpu_pct": bad}, {})

    def test_dependency_conflict_missing_and_license(self):
        snapshot = {"dependencies": {"dependencies": {"a": "1.0.0", "b": "1.0.0"},
                                    "devDependencies": {"b": "2.0.0"}}, "manifests": [],
                    "files": [], "assets": []}
        lock = {"packages": {"node_modules/a": {"version": "2.0.0"}}}
        sbom = supply(snapshot, {"package-lock.json": json.dumps(lock).encode()}, {})
        self.assertTrue({"version conflict", "conflicting dependency declarations", "missing locked dependency",
                         "missing dependency license"} <= set(sbom["findings"]))
        self.assertFalse(sbom["rights_verified"])

    def test_distinct_platform_declarations(self):
        files = {android.MANIFEST: b'<manifest><uses-permission/></manifest>'}
        result = compliance(mobile.REQUEST, android.PLAY, files)
        self.assertIn("permission mismatch", result["findings"])
        self.assertNotIn("entitlements", result)
        result = compliance(apple.REQUEST, "ios-app-store", apple.native(entitlements=["push"]))
        self.assertIn("invalid Apple declarations", result["findings"])
        self.assertNotIn("android_permissions", result)
        self.assertFalse(result["policy_verified"])

    def test_invalid_signatures(self):
        with self.assertRaises(ValueError):
            uq.signing(android.DIRECT, {"signing": {"state": "production-signed"}})
        with self.assertRaises(ValueError):
            uq.signing("ios-app-store", {"identity": {"signing": "development-signed"}})


class AttemptTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "source"
        self.output = self.root / "jobs"
        self.output.mkdir()

    def prepare(self, request=web.REQUEST, files=None, **profile):
        mobile.write_source(self.source, files or {"index.html": web.HTML})
        store = self.root / "records"
        row = register(store, self.source, request)
        self.args = (store, request["product_id"], row["audit_sha256"], self.source)
        self.pin = discover(*self.args, **profile)
        self.request = request

    def execute(self, runner, output=None):
        jobs = output or self.output
        def provider(job):
            return SyntheticProvider(jobs, project=self.request["project_id"], job=job)
        if runner is ios_production:
            grants = provider(runner.job_id(self.pin["sha256"]))
        else:
            grants = {t: provider(runner.job_id(self.pin["sha256"], t)) for t in self.request["targets"]}
        return runner.run(*self.args, self.pin, jobs, grants)

    def read(self, row, output=None):
        root = (output or self.output) / row["job"]
        path = root / uq.FILE
        return root, json.loads(path.read_bytes()), digest(path)

    def test_android_blockers_and_replay(self):
        with patch.object(android, "tools", return_value=dict.fromkeys(android.tools())):
            self.prepare(mobile.REQUEST, mobile.NATIVE, android=True)
            results = self.execute(android_production)
            for target, result in results.items():
                root, record, pin = self.read(result)
                self.assertEqual(record["target"], target)
                self.assertTrue(record["authorization"] and record["checkpoints"])
                self.assertEqual(record["stages"]["environment_ready"], "BLOCKED")
                self.assertFalse(record["stages"]["runtime_smoke"])
                self.assertEqual(uq.reconcile(root, self.source, pin), "QUARANTINE")
            self.execute(android_production)
            self.assertEqual(digest(root / uq.FILE), pin)

    def test_apple_missing_tools(self):
        with patch.object(apple.ios, "XCODE", self.root / "missing"):
            self.prepare(apple.REQUEST, apple.native(), ios=True)
            _, row, _ = self.read(self.execute(ios_production))
        self.assertFalse(row["stages"]["manufactured"])
        self.assertIn("missing missing", row["environment"]["tool_gaps"])
        self.assertEqual(row["compliance"]["entitlements"], [])

    def test_cancellation_and_missing_record(self):
        self.prepare(chromium=True)
        with patch.object(web_production, "package", side_effect=CancelledError):
            root, row, pin = self.read(self.execute(web_production)["web"])
        self.assertTrue(row["cancelled"])
        self.assertFalse(row["stages"]["package_generated"])
        (root / uq.FILE).unlink()
        self.assertEqual(uq.reconcile(root, self.source, pin), "QUARANTINE")

    def test_mutated_lock(self):
        files = {"index.js": b"void 0", "package.json": b"{}",
                 "package-lock.json": b'{"packages":{"":{}}}'}
        self.prepare(files=files, chromium=True)
        snapshot, files = inspect_with_contents(self.source)
        files["package-lock.json"] += b" "
        with self.assertRaisesRegex(ValueError, "changed plan or source"):
            uq.assess(self.root, self.pin, "web", snapshot, files)

    @unittest.skipUnless(web.BROWSER, "shared Chromium required")
    def test_browser_evidence_restart_quarantine_and_independence(self):
        self.prepare(chromium=True)
        result = self.execute(web_production)
        root, row, pin = self.read(result["web"])
        pwa, profile, pwa_pin = self.read(result["web+pwa"])
        self.assertTrue(row["stages"]["interactive"])
        scope = {k: row[k] for k in ("job", "target", "transaction", "plan_sha256", "artifact_sha256")}
        raw = json.dumps(dict(scope=scope, procedure="synthetic unit test", gate="unit", passed=True)).encode()
        report = (raw, uq._hash(raw))
        decision = review(row, budgets={"storage_bytes": 1}, reports=[report])
        self.assertEqual(decision["quality_gates"]["unit"], "LOCAL_PASS")
        self.assertEqual(decision["quality_gates"]["performance"], "FAIL")
        self.assertFalse(decision["execution_authorized"])
        for other, reports in [(profile, [report]), (row, [report, report]), (row, [(raw, "invalid")])]:
            with self.assertRaises(ValueError):
                review(other, budgets={}, reports=reports)
        self.assertFalse(row["stages"]["update_recovery"])
        self.assertTrue(profile["stages"]["update_recovery"])
        self.assertFalse(profile["stages"]["destination_qualified"])
        self.assertEqual(uq.reconcile(root, self.source, pin), "LOCAL_ONLY")
        self.assertEqual(uq.reconcile(pwa, self.source, pin), "QUARANTINE")
        second = self.root / "repeat"
        second.mkdir()
        _, repeat, _ = self.read(self.execute(web_production, second)["web"], second)
        self.assertEqual(compare(row, repeat), "OBSERVED_EQUAL")
        self.assertEqual(compare(row, profile), "DIFFERENT_INPUTS")
        self.assertEqual(compare(row, row), "SAME_ATTEMPT")
        (root / "site.zip").write_bytes(b"modified")
        self.assertEqual(uq.reconcile(root, self.source, pin), "QUARANTINE")
        self.assertEqual(uq.reconcile(pwa, self.source, pwa_pin), "LOCAL_ONLY")
        (self.source / "index.html").write_bytes(web.HTML + b" ")
        self.assertEqual(uq.reconcile(pwa, self.source, pwa_pin), "QUARANTINE")
        (self.source / "index.html").write_bytes(web.HTML)
        (pwa / "manifest.json").write_bytes(b"{}")
        self.assertEqual(uq.reconcile(pwa, self.source, pwa_pin), "QUARANTINE")

    @unittest.skipUnless(web.BROWSER, "shared Chromium required")
    def test_independent_pwa_failure(self):
        self.prepare(files={"index.html": web.HTML, "sw.js": b"bad worker"}, chromium=True)
        results = self.execute(web_production)
        self.assertTrue(self.read(results["web"])[1]["stages"]["runtime_smoke"])
        self.assertEqual(self.read(results["web+pwa"])[1]["disposition"], "QUARANTINE")
