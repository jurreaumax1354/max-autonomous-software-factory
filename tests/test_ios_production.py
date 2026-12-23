"""U05 offline synthetic fixtures. Archive-shaped data tests structure only."""
import json
from pathlib import Path
import plistlib
import struct
import subprocess
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch
from zipfile import BadZipFile
import zlib

from factory.runtime import acceptance, ios_archive as sdk, ios_profile as ios
from factory.runtime.execution_plan import discover
from factory.runtime.ios_project import PROJECT, SOURCES, project
from factory.runtime.local import digest
from factory.runtime.product_intake import register
from tools import ios_production as runner
from tools.bemax_factory_fixture import SyntheticProvider

REQUEST = dict(contract="product-intake/v1", product_id="ios-demo", product_name="Local demo",
               product_type="micro-app", product_version="1.0.0", owner="synthetic", project_id="test",
               repository="fixture/demo", rights_reference="fixture-only", targets=[ios.TARGET], tier="micro")
CONFIG = dict(bundle="org.example.fixture", version="1.0.0", build="1", family="iphone",
              minimum_os="16.0", launch="UILaunchScreen", export=ios.EXPORT, signing="unsigned",
              entitlements=[], capabilities=[], privacy="owner-review-required")


def icon():
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(3073 * 1024))) + chunk(b"IEND", b""))


def native(name="Fixture.swift", **changes):
    return {PROJECT: project(name), name: SOURCES[name], "icon.png": icon(),
            "ios.json": json.dumps(CONFIG | changes).encode()}


def write_source(root, files):
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)


class IOSTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "src"
        self.output = self.root / "jobs"
        self.output.mkdir()

    def prepare(self, files=None, **changes):
        write_source(self.src, files or native())
        store = self.root / "store"
        row = register(store, self.src, REQUEST | changes)
        args = (store, REQUEST["product_id"], row["audit_sha256"], self.src)
        self.plan = discover(*args, ios=True)
        self.info = self.plan["plan"]["destinations"][ios.TARGET]
        job = runner.job_id(self.plan["sha256"])
        self.folder = self.output / job
        self.provider = SyntheticProvider(self.output, job=job, project="test")
        self.args = (*args, self.plan, self.output, self.provider)

    def blocked(self):
        status = runner.run(*self.args)
        self.assertEqual(status["verdict"], "BLOCKED")
        self.assertEqual(acceptance.reconcile(self.folder), "UNACCEPTED")
        self.assertFalse((self.folder / "manifest.json").exists())
        self.assertFalse(status["gate_a"])
        return status

    def test_native_preflight(self):
        self.prepare(engine=["ios"])
        self.assertEqual(self.info["recipe"], "Fixture.swift")
        if self.plan["plan"]["host"]["os"] == "Linux":
            self.assertIn("requires macOS", self.info["tool_gaps"])
        with patch.object(sdk, "archive", side_effect=AssertionError):
            if self.info["tool_gaps"]:
                self.assertEqual(self.blocked()["metadata"], CONFIG)

    def test_objc_and_missing_xcode(self):
        with patch.object(ios, "XCODE", self.root / "absent/xcodebuild"):
            self.prepare(native("main.m"))
            self.assertEqual(self.info["recipe"], "main.m")
            self.assertIn("missing xcodebuild", self.blocked()["reason"])

    def test_flutter(self):
        self.prepare({"lib/main.dart": b"void main(){}", "pubspec.yaml": b"dependencies:\n  flutter:\n    sdk: flutter"})
        self.assertIn("flutter", self.blocked()["detected"])

    def test_react_native(self):
        package = {"dependencies": {"react-native": "1"}}
        lock = {"packages": {"": package, "node_modules/react-native": {"version": "1"}}}
        self.prepare({"index.js": b"void 0", "package.json": json.dumps(package).encode(),
                      "package-lock.json": json.dumps(lock).encode()})
        self.assertIn("react-native", self.blocked()["detected"])

    def test_unity(self):
        self.prepare({"ProjectSettings/ProjectVersion.txt": b"m_EditorVersion: 2022.1", "Game.cs": b"class Game {}"})
        self.assertIn("unity", self.blocked()["detected"])

    def test_missing_source_and_extra_phase(self):
        files = native()
        files[PROJECT] += b"PBXShellScriptBuildPhase"
        del files["icon.png"]
        self.prepare(files)
        self.assertFalse(self.blocked()["dependencies_verified"])

    def test_conflicting_deployment(self):
        self.prepare(native(minimum_os="17.0"))
        self.assertIn("invalid iOS", self.blocked()["reason"])

    def test_signing_and_identity(self):
        for key, value in [("bundle", "not valid"), ("build", "0"), ("version", "2.0.0"),
                           ("export", "production"), ("entitlements", ["push"]),
                           ("privacy", "approved"), ("family", "other"), ("launch", "")] + [
                               ("signing", v) for v in ios.Signing if v != ios.Signing.UNSIGNED]:
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                ios.metadata(native(**{key: value}), "1.0.0")

    def test_invalid_asset(self):
        self.prepare(native() | {"icon.png": icon()[:-5]})
        self.assertIn("PNG", self.blocked()["reason"])

    def test_source_mutation(self):
        self.prepare()
        (self.src / PROJECT).write_bytes(b"substitution")
        with self.assertRaises(ValueError):
            runner.run(*self.args)
        self.assertFalse(self.folder.exists())

    def test_plan_substitution(self):
        self.prepare()
        self.info["recipe"] = "other"
        with self.assertRaises(ValueError):
            runner.run(*self.args)

    def test_authorization_and_replay(self):
        self.prepare()
        with self.assertRaises(PermissionError):
            runner.run(*self.args[:-1], None)
        self.provider.denied = {"inventory"}
        self.blocked()
        with self.assertRaises(FileExistsError):
            runner.run(*self.args)

    def test_parallel_barrier_and_revocation(self):
        barrier = Barrier(2, timeout=4)

        def validate(data):
            barrier.wait()
            return ios.inspect_icon(data)

        def metadata(*args):
            barrier.wait()
            self.provider.revoked = True
            return ios.metadata(*args)

        self.prepare()
        with patch.object(runner, "inspect_icon", validate), patch.object(runner, "metadata", metadata):
            self.assertIn("metadata", self.blocked())
        audit = (self.folder / "audit.jsonl").read_text()
        self.assertIn('"allowed": false', audit)

    @patch.object(ios, "tools", return_value=[])
    def test_archive_interruption(self, _):
        self.prepare()
        with patch.object(sdk, "archive", side_effect=subprocess.TimeoutExpired("archive", 1)):
            self.assertEqual(self.blocked()["reason"], "TimeoutExpired")

    @patch.object(ios, "tools", return_value=[])
    def test_export_interruption(self, _):
        self.prepare()
        with patch.object(sdk, "archive"), patch.object(sdk, "inspect"), patch.object(
                sdk, "export", side_effect=OSError):
            self.assertEqual(self.blocked()["reason"], "OSError")

    def test_archive_integrity_and_export_round_trip(self):
        base = self.root / sdk.ARCHIVE
        app = base / sdk.APP
        app.mkdir(parents=True)
        binary = app / "Fixture"
        binary.write_bytes(b"\xcf\xfa\xed\xfe\x0c\x00\x00\x01" + bytes(24))
        binary.chmod(0o755)
        (app / "Assets.car").write_bytes(b"sample")
        fields = dict(CFBundleIdentifier=CONFIG["bundle"], CFBundleShortVersionString="1.0.0",
                      CFBundleVersion="1")
        (base / "Info.plist").write_bytes(plistlib.dumps(dict(ApplicationProperties=dict(
            fields, ApplicationPath="Applications/Fixture.app"))))
        (app / "Info.plist").write_bytes(plistlib.dumps(dict(fields, CFBundleExecutable="Fixture",
            CFBundlePackageType="APPL", MinimumOSVersion="16.0", UIDeviceFamily=[1],
            CFBundleSupportedPlatforms=["iPhoneOS"], UILaunchScreen={})))
        inventory = sdk.inspect(self.root, CONFIG, digest(binary))
        sdk.export(self.root, inventory)
        package = self.root / ios.EXPORT
        self.assertEqual(sdk.verify_export(self.root, inventory), digest(package))
        package.write_bytes(b"broken")
        with self.assertRaises(BadZipFile):
            sdk.verify_export(self.root, inventory)
        with self.assertRaises(ValueError):
            sdk.inspect(self.root, CONFIG | {"build": "2"}, digest(binary))
        binary.write_bytes(b"invalid")
        with self.assertRaises(ValueError):
            sdk.inspect(self.root, CONFIG, digest(binary))

    def test_project_phase_substitution(self):
        files = native()
        files[PROJECT] += b"PBXShellScriptBuildPhase"
        self.prepare(files)
        self.assertIsNone(self.blocked()["recipe"])

    def test_pinned_registry(self):
        self.prepare()
        with patch.dict(ios.REGISTRY, {"signing": "test-signed"}), self.assertRaises(ValueError):
            runner.run(*self.args)
        self.assertFalse(self.folder.exists())

    def test_installed_xcode(self):
        self.prepare()
        if self.info["tool_gaps"]:
            self.skipTest(str(self.info["tool_gaps"]))
        status = runner.run(*self.args)
        self.assertTrue(status["gate_a"], status)
        self.assertFalse(status["destination_qualified"])
        self.assertEqual(acceptance.reconcile(self.folder), "COMPLETE")
