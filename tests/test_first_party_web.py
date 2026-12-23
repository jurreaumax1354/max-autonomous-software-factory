"""The actual extracted reference is required. Fault injections use local test grants."""
from concurrent.futures import CancelledError
from copy import deepcopy
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from factory.runtime import acceptance, first_party_web as recipe, qualification
from factory.runtime.execution_plan import discover
from factory.runtime.local import digest
from factory.runtime.product_intake import register
from factory.runtime.source_snapshot import inspect_with_contents
from factory.runtime.web_package import pack, web_files
from tools import consolidated_export, proof_world_web, web_production
from tools.bemax_factory_fixture import SyntheticProvider


class ClosureTests(unittest.TestCase):
    def test_unpinned_manifest(self):
        with self.assertRaisesRegex(ValueError, "unreviewed"):
            recipe.closure({"product.json": b'{"id":"proof-world"}'})


@unittest.skipUnless(os.getenv("PROOF_WORLD_SOURCE"), "requires extracted Proof World")
class FirstPartyTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.source = root / "source"
        self.source.mkdir()
        _, self.files = inspect_with_contents(Path(os.environ["PROOF_WORLD_SOURCE"]))
        recipe.closure(self.files)
        for name, body in self.files.items():
            path = self.source / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(body)
        self.store = root / "records"
        self.plan = proof_world_web.prepare(self.store, self.source)
        self.args = self.store, "proof-world", self.plan["plan"]["checkpoint"], self.source
        self.out = root / "jobs"
        self.out.mkdir()
        job = web_production.job_id(self.plan["sha256"], "web")
        self.job = self.out / job
        self.provider = SyntheticProvider(self.out, job=job, project="max-games")

    def execute(self):
        return web_production.run(*self.args, self.plan, self.out, {"web": self.provider},
                                  first_party=True)["web"]

    def test_closed_graph_and_deterministic_link(self):
        plan = self.plan["plan"]
        linked = recipe.manufacture(self.files, plan)
        self.assertEqual(pack(linked), pack(recipe.manufacture(dict(reversed(self.files.items())), plan)))
        manifest = json.loads(linked["manufacturing.json"])
        self.assertEqual(set(manifest["resources"]), self.files.keys() - {"product.json"})
        self.assertIn(b'integrity="sha256-', linked["index.html"])
        self.assertNotIn("main.js", linked)
        self.assertFalse(plan["execution_authorized"])

    def test_no_script_or_asset_substitution(self):
        for replacement in (b'import("https://example.invalid")', b'import "../outside.js"',
                            b'eval("foo")', b'import "./missing.js"'):
            with self.subTest(replacement=replacement), self.assertRaises(ValueError):
                recipe.closure(self.files | {"main.js": replacement})
        for name in self.files:
            with self.subTest(name=name), self.assertRaises(ValueError):
                recipe.closure({k: v for k, v in self.files.items() if k != name})
        with self.assertRaises(ValueError):
            recipe.closure(self.files | {"extra.js": b""})

    def test_wrong_owner_and_scope(self):
        for updates in ({"owner": "other"}, {"targets": ["web", "web+pwa"]},
                        {"rights_reference": "fixture-only"}):
            store = self.store / next(iter(updates))
            entry = register(store, self.source, recipe.REQUEST | updates)
            with self.assertRaises(ValueError):
                discover(store, "proof-world", entry["audit_sha256"], self.source, first_party=True)

    def test_legacy_profiles_stay_restricted(self):
        with self.assertRaises(ValueError):
            web_files(self.files, "Proof World")
        with self.assertRaisesRegex(ValueError, "unsupported consolidated scope"):
            consolidated_export.prepare(*self.args)
        with self.assertRaisesRegex(ValueError, "synthetic Web targets only"):
            web_production.run(*self.args, discover(*self.args, chromium=True), self.out, {})

    def test_changed_recipe_or_source(self):
        altered = deepcopy(self.plan)
        altered["plan"]["destinations"]["web"]["recipe"]["version"] = "9"
        with self.assertRaisesRegex(ValueError, "plan mismatch"):
            web_production.run(*self.args, altered, self.out, {}, first_party=True)
        (self.source / "map.css").write_text("body{}")
        with self.assertRaisesRegex(ValueError, "differs"):
            self.execute()
        self.assertFalse(self.job.exists())

    def test_missing_or_stale_grant(self):
        for provider in (None, SyntheticProvider(self.out, job="wrong", project="max-games"),
                         SyntheticProvider(self.out, job=self.provider.job, project="max-games", expired=True)):
            self.provider = provider
            with patch.object(recipe, "manufacture", side_effect=AssertionError):
                self.assertEqual(self.execute()["verdict"], "BLOCKED")
            self.assertFalse((self.job / "site.zip").exists())

    def test_interruption_requires_fresh_workspace(self):
        with patch.object(web_production, "package", side_effect=CancelledError):
            self.assertEqual(self.execute()["verdict"], "BLOCKED")
        record = json.loads((self.job / "qualification.json").read_bytes())
        self.assertTrue(record["cancelled"])
        self.assertEqual(record["disposition"], "QUARANTINE")
        self.assertEqual(self.execute()["verdict"], "BLOCKED")
        self.assertEqual(acceptance.reconcile(self.job), "UNACCEPTED")

    @unittest.skipUnless(os.getenv("FACTORY_U03_PREVIEW") == "1", "shared Chromium required")
    def test_revoke_after_browser(self):
        from tools.proof_world_browser import qualify

        def withdraw(*args):
            evidence = qualify(*args)
            self.provider.revoked = True
            return evidence

        with patch("tools.proof_world_browser.qualify", withdraw):
            self.assertEqual(self.execute()["verdict"], "BLOCKED")
        self.assertFalse((self.job / "manifest.json").exists())
        self.assertEqual(acceptance.reconcile(self.job), "UNACCEPTED")

    @unittest.skipUnless(os.getenv("FACTORY_U03_PREVIEW") == "1", "shared Chromium required")
    def test_restart_duplicate_and_corruption(self):
        self.assertEqual(self.execute()["verdict"], "PASS")
        pin = digest(self.job / qualification.FILE)
        self.assertEqual(self.execute()["verdict"], "BLOCKED")
        self.assertEqual(qualification.reconcile(self.job, self.source, pin), "LOCAL_ONLY")
        (self.job / "site.zip").write_bytes(b"damaged")
        self.assertEqual(acceptance.reconcile(self.job), "INCONSISTENT")
        self.assertEqual(qualification.reconcile(self.job, self.source, pin), "QUARANTINE")
