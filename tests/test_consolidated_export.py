"""Single-product U07 tests. Browser work uses only the shared local Preview."""
from concurrent.futures import CancelledError
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from factory.runtime import acceptance, android_profile, product_intake
from factory.runtime.local import digest
from tools import consolidated_export as export
from tools.bemax_factory_fixture import SyntheticProvider
from test_web_production import BROWSER, HTML, REQUEST


class ConsolidatedTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "input"
        self.source.mkdir()
        (self.source / "index.html").write_bytes(HTML)
        self.store = self.root / "intake"
        self.output = self.root / "jobs"

    def prepare(self, targets=None, optional=()):
        request = REQUEST | {"targets": targets or list(product_intake.TARGETS)}
        record = product_intake.register(self.store, self.source, request)
        self.job = export.prepare(self.store, request["product_id"], record["audit_sha256"],
                                  self.source, optional)
        self.providers = {t: SyntheticProvider(self.output, job=j, project=request["project_id"])
                          for t, j in self.job["branches"].items()}

    def execute(self, **kwargs):
        return export.run(self.store, self.source, self.output, self.job, self.providers, **kwargs)

    def verify(self, pin):
        return export.reconcile(self.store, self.source, self.output, pin)

    def test_one_intake_one_plan(self):
        self.prepare()
        plan = self.job["execution"]["plan"]
        self.assertEqual(len(list(self.store.glob("*/*.json"))), 1)
        self.assertEqual(len(set(self.job["branches"].values())), 5)
        self.assertEqual(len([t for t in plan["tasks"] if t["target"] == "shared"]), 1)
        self.assertEqual(set(plan["destinations"]), set(product_intake.TARGETS))
        self.assertNotEqual(plan["destinations"]["google-play"]["candidate"]["output"],
                            plan["destinations"]["android-direct"]["candidate"]["output"])

    def test_mutated_inputs(self):
        self.prepare()
        original = self.job
        for field in ("adapter", "recipe"):
            self.job = deepcopy(original)
            self.job["execution"]["plan"]["destinations"]["web"][field] = {"version": "unknown"}
            with self.assertRaises(ValueError):
                self.execute()
        self.job = deepcopy(original)
        self.job["execution"]["plan"]["production_plan_sha256"] = "wrong"
        with self.assertRaises(ValueError):
            self.execute()
        self.job = original
        (self.source / "index.html").write_bytes(HTML + b" ")
        with self.assertRaises(ValueError):
            self.execute()
        self.assertFalse(self.output.exists())

    def test_unauthorized_selection_and_downgrade(self):
        self.prepare(["web"])
        self.providers["google-play"] = self.providers["web"]
        with self.assertRaises(ValueError):
            self.execute()
        self.prepare(optional=["google-play"])
        with self.assertRaises(ValueError):
            self.execute()
        self.assertFalse(self.output.exists())

    def test_no_delivery_or_unsupported_complete(self):
        self.assertEqual(export.verdict(["web"], {}), "REJECTED")
        for bad in [{"status": "COMPLETE", "local_pass": True},
                    {"status": "PARTIAL", "local_pass": True, "delivery_accepted": True}]:
            self.assertEqual(export.verdict(["web"], {"web": bad}), "REJECTED")
        self.assertEqual(export.verdict(["web"], {"web": {"status": "QUARANTINED"}}), "QUARANTINED")

    def test_blocked_replay_and_optional(self):
        with patch.object(android_profile, "tools", return_value=dict.fromkeys(android_profile.tools())):
            self.prepare(["android-direct", "google-play"], ["google-play"])
            result = self.execute(optional=["google-play"])
            self.assertFalse(result["branches"]["google-play"]["required"])
            self.assertEqual(result["verdict"], "BLOCKED")
            for row in result["branches"].values():
                self.assertIn("missing: java", row["blockers"])
                self.assertIsNone(row["manifest"])
            with self.assertRaises(FileExistsError):
                self.execute(optional=["google-play"])
            self.output = self.root / "other"
            with self.assertRaises(FileExistsError):
                self.execute(optional=["google-play"])

    def test_unauthorized_branch(self):
        self.prepare(["google-play", "android-direct"])
        self.providers["google-play"].revoked = True
        result = self.execute()
        self.assertEqual(result["branches"]["google-play"]["status"], "REJECTED")
        self.assertEqual(result["branches"]["android-direct"]["status"], "BLOCKED")

    def test_missing_index_after_interruption(self):
        self.prepare(["android-direct"])
        publish = export._publish

        def interrupt(path, payload, validate):
            if path.name == "index.json":
                raise InterruptedError
            publish(path, payload, validate)

        with patch.object(export, "_publish", interrupt), self.assertRaises(InterruptedError):
            self.execute()
        with self.assertRaises(FileNotFoundError):
            self.verify("missing")
        with self.assertRaises(FileExistsError):
            self.execute()

    @unittest.skipUnless(BROWSER, "shared Chromium required")
    def test_full_chain_and_evidence_reconciliation(self):
        self.prepare()
        result = self.execute()
        pin = digest(self.output / "index.json")
        self.assertEqual(self.verify(pin), result)
        self.assertEqual(result["verdict"], "PARTIAL")
        self.assertFalse(result["delivery_accepted"])
        rows = result["branches"]
        for t, row in rows.items():
            self.assertEqual(row["local_pass"], t in export.WEB)
            self.assertTrue(row["qualification_sha256"])
            self.assertTrue((self.output / row["workspace"]).is_dir())
        self.assertNotEqual(rows["web"]["artifact_sha256"], rows["web+pwa"]["artifact_sha256"])
        folder = self.output / rows["web"]["job"]
        checkpoint = digest(folder / "acceptance.json")
        with self.assertRaises(FileExistsError):
            self.execute()
        for name in ("site.zip", "manifest.json", "qualification.json"):
            path = folder / name
            saved = path.read_bytes()
            path.unlink()
            if name != "qualification.json":
                path.write_bytes(b"damaged")
            after = self.verify(pin)
            self.assertEqual(after["branches"]["web"]["status"], "QUARANTINED")
            self.assertTrue(after["branches"]["web+pwa"]["local_pass"])
            path.write_bytes(saved)
        self.assertEqual(digest(folder / "acceptance.json"), checkpoint)
        altered = self.output / "index.json"
        altered.write_bytes(export._encode(result | {"verdict": "COMPLETE"}))
        for candidate in (pin, digest(altered)):
            with self.assertRaises(ValueError):
                self.verify(candidate)

    @unittest.skipUnless(BROWSER, "shared Chromium required")
    def test_failed_sibling_and_cancelled_work(self):
        self.prepare(["web", "web+pwa"])
        with patch.object(export.web, "pwa_files", side_effect=CancelledError):
            result = self.execute()
        self.assertTrue(result["branches"]["web"]["local_pass"])
        pwa = result["branches"]["web+pwa"]
        self.assertEqual(pwa["status"], "FAILED")
        self.assertIn("CancelledError", pwa["failures"])
        self.assertEqual(acceptance.reconcile(self.output / pwa["job"]), "UNACCEPTED")
        self.assertEqual(result["verdict"], "PARTIAL")

    @unittest.skipUnless(BROWSER, "shared Chromium required")
    def test_revocation_before_acceptance(self):
        self.prepare(["web"])
        browser = export.web.chromium

        def revoke(files):
            evidence = browser(files)
            self.providers["web"].revoked = True
            return evidence

        with patch.object(export.web, "chromium", revoke):
            result = self.execute()
        self.assertEqual(result["verdict"], "REJECTED")
        self.assertFalse(list(self.output.rglob("manifest.json")))
