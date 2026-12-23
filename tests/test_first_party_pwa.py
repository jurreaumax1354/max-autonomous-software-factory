"""Use a fresh copy of the accepted first-party Web custody bundle per attempt."""
import json
import os
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from factory.runtime import acceptance, first_party_pwa as recipe
from factory.runtime.local import digest
from tools import proof_world_pwa as pwa, proof_world_browser


class RecipeTests(unittest.TestCase):
    def test_no_web_substitution(self):
        for files in ({}, {"index.html": b"arbitrary"}, {"../index.html": b"escape"}):
            with self.assertRaises(ValueError):
                recipe.manufacture(files)

    def test_no_rights_inheritance(self):
        for override in ({"distribution_authorized": True}, {"target": "web"},
                         {"recipe": "max-native-esmodule-web/v1"}, {"source_sha256": ""}):
            with self.assertRaises(ValueError):
                recipe.bind({}, recipe.decision() | override)


@unittest.skipUnless(os.getenv("PROOF_WORLD_CUSTODY"), "accepted Web custody required")
class BranchTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.custody = copytree(os.environ["PROOF_WORLD_CUSTODY"], Path(temp.name) / "proof")
        self.root = self.custody / "pwa"
        self.job = pwa.prepare(self.custody, recipe.decision())
        self.folder = self.root / self.job["branches"][recipe.TARGET]
        self.grant = pwa.export.SyntheticProvider(self.root, job=self.folder.name, project="max-games")

    def run_local(self):
        return pwa.run(self.custody, self.root, self.job, self.grant)

    def test_changed_plan(self):
        self.job["execution"]["plan"]["profile"] = "max-native-esmodule-web/v1"
        with self.assertRaises(ValueError):
            self.run_local()
        self.assertFalse(self.root.exists())

    def test_changed_source(self):
        (self.custody / "input/source/world.js").write_bytes(b"substitution")
        with self.assertRaises(ValueError):
            self.run_local()

    def test_expiration(self):
        self.grant.expired = True
        with self.assertRaises(PermissionError):
            self.run_local()
        self.assertFalse((self.folder / "site.zip").exists())

    def test_wrong_branch(self):
        self.grant.job = self.job["branches"]["web"]
        with self.assertRaises(PermissionError):
            self.run_local()

    def test_unauthorized_replay(self):
        self.grant.revoked = True
        with self.assertRaises(PermissionError):
            self.run_local()
        self.root = self.custody / "retry"
        self.grant.revoked = False
        self.grant.root = self.root
        with self.assertRaises(FileExistsError):
            self.run_local()

    def test_corrupt_candidate(self):
        pack = pwa.export.web.package

        def substitute(root, files, record):
            result = pack(root, files, record)
            (root / "site.zip").write_bytes(b"bad")
            return result

        with patch.object(pwa.export.web, "package", substitute), self.assertRaises(ValueError):
            self.run_local()
        self.assertFalse((self.folder / "acceptance.json").exists())

    @unittest.skipUnless(os.getenv("FACTORY_U03_PREVIEW") == "1", "shared Chromium required")
    def test_revocation_before_commit(self):
        qualify = proof_world_browser.qualify

        def revoke(*args):
            result = qualify(*args)
            self.grant.revoked = True
            return result

        with patch.object(proof_world_browser, "qualify", revoke), self.assertRaises(PermissionError):
            self.run_local()
        self.assertFalse((self.folder / "acceptance.json").exists())

    @unittest.skipUnless(os.getenv("FACTORY_U03_PREVIEW") == "1", "shared Chromium required")
    def test_interrupted_acceptance(self):
        publish = acceptance._publish

        def interrupt(path, data, guard):
            if path.name == "manifest.json":
                raise InterruptedError()
            publish(path, data, guard)

        with patch.object(acceptance, "_publish", interrupt), self.assertRaises(InterruptedError):
            self.run_local()
        self.assertTrue((self.folder / "acceptance.json").exists())
        self.assertNotEqual(acceptance.reconcile(self.folder), "COMPLETE")
        self.assertFalse((self.root / "index.json").exists())

    @unittest.skipUnless(os.getenv("FACTORY_U03_PREVIEW") == "1", "shared Chromium required")
    def test_offline_and_custody(self):
        index = self.run_local()
        pin = digest(self.root / "index.json")
        branch = index["branches"][recipe.TARGET]
        self.assertTrue(branch["local_pass"])
        self.assertNotEqual(branch["artifact_sha256"], index["branches"]["web"]["artifact_sha256"])
        self.assertFalse(index["delivery_accepted"])
        evidence = json.loads((self.folder / "qualification.json").read_bytes())
        launch = evidence["browser"]["lifecycle"]["offline_launch"]
        self.assertTrue(launch["exercise"]["interrupted_write"] and launch["reload"]["ok"])
        self.assertEqual(launch["shell"]["verified"], len(branch["inventory"]) - 1)
        for name in ("site.zip", "manifest.json", "acceptance.json", "qualification.json", "audit.jsonl"):
            path = self.folder / name
            data = path.read_bytes()
            path.write_bytes(data + b" ")
            with self.subTest(name=name), self.assertRaises(ValueError):
                pwa.reconcile(self.custody, self.root, pin)
            path.write_bytes(data)
        self.assertEqual(index, pwa.reconcile(self.custody, self.root, pin))
