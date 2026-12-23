"""Offline U03 tests. Shared browser tests require the documented loopback preview."""
from copy import deepcopy
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from threading import Barrier
from unittest.mock import patch
from zipfile import BadZipFile

from factory.runtime import acceptance
from factory.runtime.execution_plan import discover
from factory.runtime.product_intake import register
from factory.runtime.web_package import inventory, pack, pwa_files, verify_package, web_files
from tools import web_production as production
from tools.bemax_factory_fixture import SyntheticProvider

BROWSER = os.environ.get("FACTORY_U03_PREVIEW") == "1"
REQUEST = dict(contract="product-intake/v1", product_id="tally", product_name="Tally",
               product_type="micro-app", product_version="1", owner="synthetic",
               repository="fixture/tally", project_id="test", rights_reference="fixture-only",
               targets=["web", "web+pwa"], tier="micro")
HTML = b'<main><h1>Tally</h1><button data-count="0">Count</button></main>'


class WebTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "input"
        self.source.mkdir()
        self.output = self.root / "jobs"
        self.output.mkdir()
        (self.source / "index.html").write_bytes(HTML)

    def prepare(self, chromium=True):
        store = self.root / "intake"
        entry = register(store, self.source, REQUEST)
        self.args = [store, "tally", entry["audit_sha256"], self.source]
        self.plan = discover(*self.args, chromium=chromium)
        self.providers = {t: SyntheticProvider(self.output, job=production.job_id(self.plan["sha256"], t),
                                                project="test") for t in REQUEST["targets"]}

    def execute(self):
        return production.run(*self.args, self.plan, self.output, self.providers)

    def test_untrusted_content(self):
        for html in (b'<script>alert(1)</script>', b'<img alt="x" src="lost.png">',
                     b'<main onclick="go()">Hi</main>', b'<h1>unclosed'):
            with self.subTest(html=html), self.assertRaises(ValueError):
                web_files({"index.html": html}, "Tally")

    def test_existing_pwa_and_invalid_resources(self):
        web = web_files({"index.html": HTML}, "Tally")
        pwa = pwa_files(web, "Tally", {})
        supplied = {k: pwa[k] for k in pwa.keys() - web.keys()}
        self.assertEqual(pwa_files(web, "Tally", supplied), pwa)
        for key in ("manifest.webmanifest", "sw.js", "icon192.png"):
            with self.assertRaisesRegex(ValueError, "unsupported supplied"):
                pwa_files(web, "Tally", {key: b"corrupt"})
        self.assertNotIn("sw.js", web)

    def test_missing_or_denied_authorization(self):
        self.prepare()
        self.providers["web"].denied = {"build"}
        with patch.object(production, "package", side_effect=AssertionError):
            result = self.execute()
        self.assertEqual(result["web"]["verdict"], "BLOCKED")
        self.assertEqual(result["web+pwa"]["verdict"], "BLOCKED")
        self.assertFalse(list(self.output.rglob("site.zip")))
        self.providers.clear()
        self.assertIn("provider", self.execute()["web"]["reason"])

    def test_plan_and_source_changes(self):
        self.prepare()
        for field in ("recipe", "adapter"):
            original = deepcopy(self.plan)
            self.plan["plan"]["destinations"]["web"][field]["version"] = "9"
            with self.assertRaisesRegex(ValueError, "plan mismatch"):
                self.execute()
            self.plan = original
        (self.source / "index.html").write_text("<main>Other</main>")
        with self.assertRaisesRegex(ValueError, "pinned"):
            self.execute()
        self.assertFalse(list(self.output.iterdir()))

    def test_unsupported_recipe_and_missing_tool(self):
        (self.source / "package.json").write_text('{"scripts":{"build":"vite build"}}')
        self.prepare()
        self.assertEqual(self.execute()["web"]["verdict"], "BLOCKED")
        (self.source / "package.json").unlink()
        with patch("factory.runtime.execution_plan.os.access", return_value=False):
            self.prepare()
            self.assertEqual(self.execute()["web"]["verdict"], "BLOCKED")

    def test_corrupted_package(self):
        path = self.root / "bad.zip"
        files = {"index.html": HTML}
        for data in (b"bad", pack({}), pack({"index.html": b"other"})):
            path.write_bytes(data)
            with self.assertRaises((BadZipFile, ValueError)):
                verify_package(path, inventory(files))

    def test_browser_missing(self):
        self.prepare()
        with patch.object(production, "chromium", side_effect=FileNotFoundError):
            self.assertEqual(self.execute()["web"]["verdict"], "BLOCKED")
        self.assertFalse(list(self.output.rglob("manifest.json")))

    @unittest.skipUnless(BROWSER, "requires shared Chromium preview")
    def test_lifecycle_reproducibility_replay_and_recovery(self):
        self.prepare()
        barrier = Barrier(2, timeout=3)

        def concurrent(fn):
            def checked(*args):
                barrier.wait()
                return fn(*args)
            return checked

        with patch.object(production, "web_files", concurrent(web_files)), patch.object(
                production, "inventory", lambda x: concurrent(inventory)(x) if set(x) == {"index.html"} else inventory(x)):
            results = self.execute()
        for target, row in results.items():
            self.assertEqual(row["verdict"], "PASS", row)
            job = self.output / row["job"]
            self.assertEqual(acceptance.reconcile(job), "COMPLETE")
            events = [json.loads(x) for x in (job / "audit.jsonl").read_text().splitlines()]
            checks = next(e["evidence"] for e in events if e["event"] == "browser")
            if target == "web+pwa":
                lifecycle = checks["lifecycle"]
                self.assertEqual(lifecycle["interrupted"]["state"], "redundant")
                self.assertNotEqual(lifecycle["updated"]["cache"], lifecycle["restored"]["cache"])
                self.assertTrue(lifecycle["offline_launch"]["ok"] and lifecycle["corrupt_cache"]["ok"])
            else:
                self.assertNotIn("lifecycle", checks)
                self.assertTrue(any(e["event"] == "parallel" for e in events))
        self.assertNotEqual(results["web"]["artifact"], results["web+pwa"]["artifact"])
        self.assertEqual(self.execute()["web"]["verdict"], "BLOCKED")
        self.output = self.root / "second"
        self.output.mkdir()
        self.prepare()
        self.assertEqual(self.execute(), results)
        job = self.output / results["web"]["job"]
        (job / "site.zip").write_bytes(b"changed")
        self.assertEqual(acceptance.reconcile(job), "INCONSISTENT")

    @unittest.skipUnless(BROWSER, "requires shared Chromium preview")
    def test_web_pass_independent_pwa_block(self):
        (self.source / "sw.js").write_text("bad worker")
        self.prepare()
        result = self.execute()
        self.assertEqual(result["web"]["verdict"], "PASS")
        self.assertEqual(result["web+pwa"]["verdict"], "BLOCKED")
        self.assertFalse((self.output / result["web+pwa"]["job"] / "manifest.json").exists())

    @unittest.skipUnless(BROWSER, "requires shared Chromium preview")
    def test_interruption_after_commit(self):
        self.prepare()
        publish = acceptance._publish

        def interrupt(path, data, validate):
            if path.name == "manifest.json":
                raise OSError("interrupted")
            publish(path, data, validate)

        with patch.object(acceptance, "_publish", interrupt):
            row = self.execute()["web"]
        self.assertEqual(row["verdict"], "BLOCKED")
        self.assertEqual(acceptance.reconcile(self.output / row["job"]), "COMMITTED_INCOMPLETE")
        self.assertFalse(list(self.output.rglob("report.json")))

    @unittest.skipUnless(BROWSER, "requires shared Chromium preview")
    def test_existing_worker_offline_failure(self):
        base = web_files({"index.html": HTML}, "Tally")
        existing = pwa_files(base, "Tally", {})
        for name in existing.keys() - base.keys():
            (self.source / name).write_bytes(existing[name])
        self.prepare()
        with patch("tools.web_browser.lifecycle", side_effect=ValueError("offline failure")):
            result = self.execute()
        self.assertEqual(result["web"]["verdict"], "PASS")
        self.assertEqual(result["web+pwa"]["verdict"], "BLOCKED")
        self.assertIn("offline failure", result["web+pwa"]["reason"])

    @unittest.skipUnless(BROWSER, "requires shared Chromium preview")
    def test_revoked_after_browser_validation(self):
        self.prepare()
        real = production.chromium

        def withdraw(files):
            evidence = real(files)
            self.providers["web"].revoked = True
            return evidence

        with patch.object(production, "chromium", withdraw):
            result = self.execute()
        self.assertEqual(result["web"]["verdict"], "BLOCKED")
        self.assertFalse(list(self.output.rglob("acceptance.json")))
