"""Negative bundle inventory tests. No test data is an Apple artifact."""
from pathlib import Path
import plistlib
import runpy
import tempfile
import unittest

RECIPE = Path(__file__).resolve().parents[1] / "products/proof-world/mobile/ios/build.py"
ios = runpy.run_path(str(RECIPE))


class IOSInventoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "ProofWorld").write_bytes(b"invalid executable")
        (self.root / "Info.plist").write_bytes(plistlib.dumps(ios["INFO"]))
        self.engine = self.root / "engine.js"
        self.engine.write_bytes(b"test-only")
        self.digest = ios["sha"](self.engine)

    def reject(self, pattern):
        with self.assertRaisesRegex(ValueError, pattern):
            ios["inventory"](self.root, self.digest)

    def test_engine_substitution(self):
        self.engine.write_bytes(b"changed")
        self.reject("engine mismatch")

    def test_bundle_id_substitution(self):
        (self.root / "Info.plist").write_bytes(plistlib.dumps(dict(ios["INFO"], CFBundleIdentifier="other")))
        self.reject("identity")

    def test_reject_non_macho(self):
        (self.root / "ProofWorld").chmod(0o700)
        self.reject("Mach-O")

    def test_refuse_provisioning_or_extra_files(self):
        (self.root / "embedded.mobileprovision").touch()
        self.reject("unexpected bundle")

    def test_reject_redirected_member(self):
        self.engine.unlink()
        self.engine.symlink_to(self.root / "ProofWorld")
        self.reject("unsafe bundle")
