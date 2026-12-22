"""Synthetic, offline source exports only."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from factory.core.models import ProductionTier
from factory.runtime.bemax_interop import Submission
from factory.runtime.product_intake import reconcile, register
from factory.runtime.source_snapshot import inspect_source

REQUEST = {
    "contract": "product-intake/v1", "product_id": "fixture-tap", "product_name": "Tap ten",
    "product_type": "game", "product_version": "1.0", "project_id": "synthetic-games",
    "owner": "fixture-owner", "repository": "fixture/tap", "rights_reference": "fixture-only",
    "targets": ["web", "android-direct", "google-play", "ios-app-store", "web+pwa"],
}


class IntakeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.store = self.root / "records"
        self.source = self.root / "export"
        self.source.mkdir()
        self.index = self.source / "index.html"
        self.index.write_text('<button onclick="if(++n===10)this.textContent=\'Win!\'">Tap</button>'
                              '<script>let n=0</script>')
        self.archive = self.root / "app.zip"

    def plan(self, **updates):
        return register(self.store, self.source, REQUEST | updates)

    def test_game_selection_and_unchanged_input(self):
        original = self.index.read_bytes()
        record = self.plan()
        plan = record["plan"]
        self.assertEqual(set(plan["destinations"]), set(REQUEST["targets"]))
        self.assertNotEqual(plan["destinations"]["web"]["checks"],
                            plan["destinations"]["web+pwa"]["checks"])
        for row in plan["destinations"].values():
            self.assertTrue(row["requested"])
            self.assertEqual(row["technically_supported"], "unverified")
            self.assertEqual(row["buildable"], "unverified")
            self.assertFalse(row["qualified"] or row["export_ready"] or row["distribution_authorized"])
        self.assertEqual(plan["intake"]["snapshot"]["files"][0]["sha256"], sha256(original).hexdigest())
        self.assertEqual(self.index.read_bytes(), original)
        self.assertEqual(list(self.source.iterdir()), [self.index])

    def test_micro_app_zip_matches_directory(self):
        self.index.write_text('<input oninput="out.value=this.value.length"><output id="out"></output>')
        with ZipFile(self.archive, "w", compression=ZIP_DEFLATED) as z:
            z.write(self.index, "index.html")
        request = REQUEST | dict(product_type="micro-app", product_name="Length", product_id="length",
                                 repository="fixture/length", project_id="synthetic-apps", targets=["web"])
        first = register(self.store, self.archive, request)
        second = register(self.root / "other", self.source, request)
        self.assertEqual(first["plan_sha256"], second["plan_sha256"])
        self.assertEqual(first["plan"]["intake"]["snapshot"]["build_system_hint"], "static-web")

    def test_required_and_optional_metadata(self):
        for key in ("rights_reference", "owner", "project_id", "repository", "product_name"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                self.plan(**{key: ""})
        self.assertIn("undeclared: privacy", self.plan()["plan"]["blockers"])

    def test_unknown_engine_and_missing_build(self):
        self.index.unlink()
        (self.source / "main.py").write_text('print("offline")')
        blockers = self.plan()["plan"]["blockers"]
        self.assertIn("unknown engine or framework", blockers)
        self.assertIn("missing supported build configuration", blockers)

    def test_invalid_structure(self):
        self.index.unlink()
        with self.assertRaises(ValueError):
            self.plan()
        with self.assertRaises(ValueError):
            register(self.source / "nested", self.source, REQUEST)
        self.assertFalse((self.source / "nested").exists())

    def test_selection_validation_and_tier(self):
        for targets in ([], ["desktop"], ["web+pwa"], ["web", "web"]):
            with self.assertRaises(ValueError):
                self.plan(targets=targets)
        for tier in ProductionTier:
            self.assertEqual(self.plan(tier=tier.value)["plan"]["intake"]["request"]["tier"], tier.value)

    def test_idempotency_and_collision(self):
        first = self.plan()
        self.assertEqual(first, self.plan(targets=REQUEST["targets"][::-1]))
        for key in ("repository", "owner", "project_id"):
            with self.assertRaisesRegex(ValueError, "collision"):
                self.plan(**{key: "other"})

    def test_mutation_and_revision_pin(self):
        first = self.plan(source_revision="pinned")
        self.index.write_text("<p>changed</p>")
        with self.assertRaises(ValueError):
            reconcile(self.store, REQUEST["product_id"], first["audit_sha256"], self.source)
        with self.assertRaises(ValueError):
            self.plan(source_revision="pinned")
        second = self.plan(source_revision="new")
        self.assertNotEqual(first["plan"]["intake"]["source_sha256"],
                            second["plan"]["intake"]["source_sha256"])

    def test_immutable_revisions_and_rollback(self):
        first = self.plan()
        path = self.store / REQUEST["product_id"] / "00000001.json"
        original = path.read_bytes()
        second = self.plan(targets=["web"])
        third = self.plan(targets=["web"], scope=["local"], build_requirements=["new"])
        self.assertEqual(third["revision"], 3)
        self.assertEqual(second["previous"], first["audit_sha256"])
        self.assertNotEqual(second["plan_sha256"], third["plan_sha256"])
        self.assertEqual(path.read_bytes(), original)
        path.with_name("00000003.json").unlink()
        with self.assertRaises(ValueError):
            reconcile(self.store, REQUEST["product_id"], third["audit_sha256"])

    def test_restart_and_tampering(self):
        first = self.plan()
        args = [sys.executable, "-m", "factory.runtime.product_intake", str(self.store),
                "--verify", REQUEST["product_id"], first["audit_sha256"], "--source", str(self.source)]
        self.assertEqual(json.loads(subprocess.check_output(args)), first)
        path = self.store / REQUEST["product_id"] / "00000001.json"
        path.write_bytes(path.read_bytes().replace(b'Tap ten', b'Changed'))
        with self.assertRaises(ValueError):
            self.plan()

    def test_no_execution_or_authorization(self):
        marker = self.root / "ran"
        scripts = {"build": f"touch {marker}"}
        (self.source / "package.json").write_text(json.dumps({"scripts": scripts}))
        record = self.plan()
        self.assertFalse(marker.exists())
        self.assertFalse(record["plan"]["execution_authorized"])
        with self.assertRaises((ValueError, TypeError)):
            Submission.parse(record["plan"])
        for key in ("grant_reference", "execution_authorized"):
            with self.assertRaises(ValueError):
                self.plan(**{key: "allow"})
        self.assertFalse(list(self.store.rglob("manifest.json")))

    def test_dependency_and_assets(self):
        package = {"dependencies": {"react": "19"}}
        (self.source / "package.json").write_text(json.dumps(package))
        (self.source / "assets").mkdir()
        (self.source / "assets/text.txt").write_text("label")
        with self.assertRaisesRegex(ValueError, "lock"):
            self.plan()
        lock = self.source / "package-lock.json"
        lock.write_text(json.dumps({"packages": {"": {}}}))
        with self.assertRaisesRegex(ValueError, "disagree"):
            self.plan()
        lock.write_text(json.dumps({"packages": {"": package, "node_modules/react": {"version": "19"}}}))
        snapshot = self.plan()["plan"]["intake"]["snapshot"]
        self.assertEqual(snapshot["dependencies"]["dependencies"], {"react": "19"})
        self.assertEqual(snapshot["assets"], ["assets/text.txt"])
        self.assertIn("missing npm build script", snapshot["findings"])

    def test_malformed_zip(self):
        self.archive.write_bytes(b"bad")
        with self.assertRaises(ValueError):
            inspect_source(self.archive)

    def test_zip_paths_and_links(self):
        link = ZipInfo("x.html")
        link.external_attr = 0o120777 << 16
        for item in ("../x.html", "/x.html", "C:/x.html", "sub\\x.html", "INDEX.html", link):
            with ZipFile(self.archive, "w") as z:
                z.writestr("index.html", "a")
                z.writestr(item, "b")
            with self.subTest(item=item), self.assertRaises(ValueError):
                inspect_source(self.archive)
        self.assertFalse((self.root / "x.html").exists())

    def test_unsafe_directory(self):
        link = self.source / "link"
        link.symlink_to(self.root)
        with self.assertRaises(ValueError):
            self.plan()
        link.unlink()
        self.index.chmod(0o755)
        with self.assertRaises(ValueError):
            self.plan()
        self.index.chmod(0o644)
        self.index.write_bytes(b"\x7fELFpayload")
        with self.assertRaises(ValueError):
            self.plan()

    def test_limits(self):
        with ZipFile(self.archive, "w") as z:
            z.write(self.index, "index.html")
            z.writestr("second.js", "more")
        for key in ("MAX_ARCHIVE", "MAX_FILES", "MAX_FILE", "MAX_TOTAL", "SECONDS"):
            with self.subTest(limit=key), patch("factory.runtime.source_snapshot." + key, 0):
                with self.assertRaises(ValueError):
                    inspect_source(self.archive)

    def test_incomplete_web_inputs(self):
        for name in ("missing.js", "../outside.js", "%2e%2e/escaped.js"):
            self.index.write_text(f'<script src="{name}"></script>')
            with self.assertRaises(ValueError):
                self.plan()
        self.index.write_text('<script src="https://invalid.example/script.js"></script>')
        self.assertIn("nonlocal web input requires review", self.plan()["plan"]["blockers"])
        self.index.rename(self.source / "fragment.html")
        with self.assertRaisesRegex(ValueError, "entry point"):
            self.plan()

    def test_parent_symlink(self):
        link = self.root / "alias"
        link.symlink_to(self.root)
        with self.assertRaises(ValueError):
            inspect_source(link / "export")

    def test_operator_import_and_independent_rehash(self):
        request = self.root / "request.json"
        request.write_text(json.dumps(REQUEST))
        result = subprocess.check_output([
            sys.executable, "-m", "factory.runtime.product_intake", str(self.store),
            "--request", str(request), "--source", str(self.source)])
        record = json.loads(result)
        encoded = json.dumps(record["plan"], sort_keys=True).encode()
        self.assertEqual(record["plan_sha256"], sha256(encoded).hexdigest())
        self.assertEqual(record, reconcile(self.store, REQUEST["product_id"], record["audit_sha256"]))
