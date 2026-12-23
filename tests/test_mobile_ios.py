"""Negative bundle inventory tests. No test data is an Apple artifact."""
from pathlib import Path
import plistlib
import runpy
import struct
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

    def test_arm64_prefix_alone_is_not_an_executable(self):
        binary = self.root / "ProofWorld"
        binary.chmod(0o700)
        for kind, size in [(6, 8), (2, 4096)]:
            binary.write_bytes(struct.pack("<8I", 0xFEEDFACF, 0x0100000C, 0, kind, 1, size, 0, 0)
                               + bytes(16))
            self.reject("Mach-O")

    def test_device_metadata_rejects_simulator_and_conflicting_targets(self):
        check = ios["validate_device"]
        check("arm64", "  platform IOS\n  minos 16.0")
        for platform, target in [("IOSSIMULATOR", "16.0"), ("IOS", "17.0"), ("MACOS", "16.0")]:
            with self.assertRaises(ValueError):
                check("arm64", f"platform {platform}\nminos {target}")
        with self.assertRaises(ValueError):
            check("arm64", "platform IOS\nminos 16.0\nplatform IOSSIMULATOR")

    def test_toolchain_requires_owner_pin_and_compatible_versions(self):
        check = ios["validate_toolchain"]
        versions = dict(xcode="Xcode 16.1\nBuild version TEST", compiler="Apple Swift version 6.0",
                        sdk="18.1")
        check(versions, "TEST")
        for pin in (None, "OTHER"):
            with self.assertRaises(ValueError):
                check(versions, pin)
        for bad in [dict(xcode="Xcode 16.1 RC\nBuild version TEST"), dict(sdk="15.5"),
                    dict(compiler="Apple Swift version 5.6"), dict(compiler="Swift version 6.0")]:
            with self.assertRaises(ValueError):
                check(versions | bad, "TEST")

    def test_refuse_provisioning_or_extra_files(self):
        (self.root / "embedded.mobileprovision").touch()
        self.reject("unexpected bundle")

    def test_reject_redirected_member(self):
        self.engine.unlink()
        self.engine.symlink_to(self.root / "ProofWorld")
        self.reject("unsafe bundle")
