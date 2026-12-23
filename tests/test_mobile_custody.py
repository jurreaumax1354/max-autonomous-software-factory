import os
from pathlib import Path
import tempfile
import unittest

from factory.runtime.acceptance import _hash
from factory.runtime.product_intake import _digest
from tools import mobile_custody as custody
from tools.proof_world_mobile import prepare, TARGETS


@unittest.skipUnless(os.getenv("PROOF_WORLD_SOURCE"), "requires reviewed Proof World source")
class CustodyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "work"
        self.source = Path(os.environ["PROOF_WORLD_SOURCE"])
        self.plan = prepare(self.source, self.path)
        self.pin = _digest(self.plan)

    def test_distinct_blocked_destinations(self):
        ids = set()
        for target in TARGETS:
            scope = custody.branch(self.path, self.pin, target)
            q, b = custody.records(scope, target + "-1", b"test", "no worker")
            ids.add(b["branch_id"])
            self.assertEqual(b["qualification_sha256"], _digest(q))
            self.assertIsNone(b["artifact_sha256"])
            self.assertFalse(b["authorized"] or q["gate_a"])
        self.assertEqual(len(ids), 3)

    def test_no_custody_for_changed_source_or_asset(self):
        with self.assertRaises(ValueError):
            custody.branch(self.path, "0" * 64, "google-play")
        (self.path / "engine.js").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "engine substitution"):
            custody.branch(self.path, self.pin, "android-direct")

    def test_no_recipe_or_evidence_substitution(self):
        scope = custody.branch(self.path, self.pin, "ios-app-store")
        with self.assertRaises(ValueError):
            custody.records(scope, "ios", b"log", "unsigned", job=self.root)
        (self.root / "evidence.json").write_bytes(b'{"recipe":"other"}')
        with self.assertRaisesRegex(ValueError, "inspection scope"):
            custody.inspect(scope, self.root, _hash((self.root / "evidence.json").read_bytes()))
        scope["binding"]["target"] = "google-play"
        with self.assertRaises(ValueError):
            custody.records(scope, "ios", b"log", "no worker")

    def test_changed_model_never_linked(self):
        import shutil
        copy = self.root / "changed"
        shutil.copytree(self.source, copy)
        (copy / "max-core/world/proof.js").write_text("throw Error()")
        out = self.root / "rejected"
        with self.assertRaisesRegex(ValueError, "inventory"):
            prepare(copy, out)
        self.assertFalse(out.exists())

    def test_no_reuse_of_dirty_directory(self):
        with self.assertRaises(FileExistsError):
            prepare(self.source, self.path)
        self.assertEqual(_hash((self.path / "source.json").read_bytes()), self.pin)
