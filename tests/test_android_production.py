"""U04: synthetic source and negative fixtures. No simulated package can pass Gate A."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch
from zipfile import BadZipFile, ZipFile

from factory.runtime import acceptance, android_profile as profile
from factory.runtime.android_package import inspect_archive, validate_metadata
from factory.runtime.android_profile import DIRECT, PLAY, GRADLE, MANIFEST, JAVA, OUTPUTS, Signing
from factory.runtime.execution_plan import discover
from factory.runtime.product_intake import register
from tools import android_production as production
from tools.bemax_factory_fixture import SyntheticProvider

REQUEST = dict(contract="product-intake/v1", product_id="android-demo", product_name="Local demo",
               product_type="micro-app", product_version="1.0", owner="synthetic", project_id="test",
               repository="fixture/demo", rights_reference="fixture-only", targets=[PLAY, DIRECT], tier="micro")
APP = "org.example.synthetic"
NATIVE = {
    GRADLE: b'''plugins { id "com.android.application" }
android {
    compileSdk 35
    defaultConfig {
        applicationId "org.example.synthetic"
        minSdk 24
        targetSdk 35
        versionCode 1
        versionName "1.0"
    }
}''',
    MANIFEST: profile.manifest(APP, "1.0", "1"),
    JAVA: b'''package org.example.synthetic;
public class MainActivity extends android.app.Activity {
  protected void onCreate(android.os.Bundle state) {
    super.onCreate(state);
    android.widget.TextView view = new android.widget.TextView(this);
    view.setText("Local demo");
    setContentView(view);
  }
}''',
    "app/src/main/res/values/strings.xml": b'<resources><string name="app_name">Local demo</string></resources>',
}


def write_source(root, files):
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)


class AndroidTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "src"
        self.output = self.root / "jobs"
        self.output.mkdir()

    def prepare(self, files=NATIVE, targets=(PLAY, DIRECT)):
        write_source(self.src, files)
        store = self.root / "store"
        row = register(store, self.src, REQUEST | {"targets": list(targets)})
        self.args = [store, REQUEST["product_id"], row["audit_sha256"], self.src]
        self.pin = discover(*self.args, android=True)
        self.providers = {t: SyntheticProvider(self.output, project="test",
                          job=production.job_id(self.pin["sha256"], t)) for t in targets}
        return self.pin["plan"]["destinations"]

    def run_jobs(self):
        return production.run(*self.args, self.pin, self.output, self.providers)

    def test_native_profiles_are_independent(self):
        branches = self.prepare()
        for target in OUTPUTS:
            self.assertEqual(branches[target]["identity"]["application_id"], APP)
            self.assertEqual(branches[target]["candidate"]["output"], OUTPUTS[target])
        self.assertNotEqual(branches[PLAY]["tool_paths"], branches[DIRECT]["tool_paths"])

    def test_flutter(self):
        self.assertIsNone(self.prepare({"pubspec.yaml": b"name: demo\ndependencies:\n  flutter:\n    sdk: flutter\n",
                                        "lib/main.dart": b"void main() {}"})[PLAY]["recipe"])

    def test_react_native(self):
        deps = {"dependencies": {"react-native": "0.80.0"}}
        lock = {"packages": {"": deps, "node_modules/react-native": {"version": "0.80.0"}}}
        branch = self.prepare({"index.js": b"export default 1", "package.json": json.dumps(deps).encode(),
                               "package-lock.json": json.dumps(lock).encode()})[DIRECT]
        self.assertEqual(branch["detected"], "react-native")
        self.assertIsNone(branch["recipe"])

    def test_unity_and_unsupported(self):
        engine = {"ProjectSettings/ProjectVersion.txt": b"m_EditorVersion: 2022.3", "C.cs": b"class C {}"}
        branch = self.prepare(engine)[PLAY]
        self.assertEqual(branch["detected"], "unity")
        self.assertIsNone(branch["recipe"])

    def test_unsupported(self):
        branch = self.prepare({"main.py": b"pass"})[DIRECT]
        self.assertIsNone(branch["detected"])
        self.assertIsNone(branch["recipe"])

    def test_invalid_native_configuration(self):
        for change in (b"bad", NATIVE[GRADLE].replace(b"synthetic", b"1bad"),
                       NATIVE[GRADLE].replace(b"1.0", b"2.0"), NATIVE[GRADLE]+b" signingConfigs {}",
                       NATIVE[GRADLE]+b" dependencies {}"):
            with self.subTest(config=change), self.assertRaises(ValueError):
                profile.native_inputs(NATIVE | {GRADLE: change}, REQUEST)
        with self.assertRaises(ValueError):
            profile.native_inputs(NATIVE | {MANIFEST: b"<manifest/>"}, REQUEST)

    def test_signing_boundary(self):
        for state in (Signing.UNSIGNED, Signing.DEBUG, Signing.PRODUCTION, "unknown"):
            with self.assertRaises(ValueError):
                profile.signing_policy(state)
        self.assertFalse(profile.signing_policy(Signing.TEST)["production_ready"])

    def test_corrupt_and_swapped_layouts(self):
        for target in OUTPUTS:
            path = self.root / OUTPUTS[target]
            path.write_bytes(b"not a package")
            with self.assertRaises(BadZipFile):
                inspect_archive(path, target)
            with ZipFile(path, "w") as z:
                z.writestr("classes.dex" if target == PLAY else "BundleConfig.pb", b"invalid")
            with self.assertRaises(ValueError):
                inspect_archive(path, target)

    def test_compiled_identity(self):
        identity = profile.native_inputs(NATIVE, REQUEST)
        for target, body in [(PLAY, NATIVE[MANIFEST]),
                             (DIRECT, b"package: name='org.example.synthetic' versionCode='1' versionName='1.0'")]:
            validate_metadata(target, body, identity)
            with self.assertRaises(ValueError):
                validate_metadata(target, body.replace(b"1.0", b"2.0"), identity)

    def test_changed_inputs(self):
        self.prepare()
        original = deepcopy(self.pin)
        self.pin["plan"]["destinations"][PLAY]["candidate"]["version"] = "99"
        with self.assertRaises(ValueError):
            self.run_jobs()
        self.pin = original
        (self.src / JAVA).write_bytes(NATIVE[JAVA]+b" ")
        with self.assertRaises(ValueError):
            self.run_jobs()
        self.assertFalse(list(self.output.iterdir()))

    def test_denied_without_tools(self):
        self.prepare(targets=[PLAY])
        self.providers[PLAY].denied = {"initialize"}
        self.assertEqual(self.run_jobs()[PLAY]["reason"], "provider_denied")

    def test_missing_dependency_parallel_isolation_and_replay(self):
        missing = {k: None for k in profile.tools()}
        with patch.object(profile, "tools", return_value=missing):
            self.prepare()
            self.providers[DIRECT].revoked = True
            barrier = Barrier(2, timeout=4)
            original = production.branch

            def synchronize(*args):
                barrier.wait()
                return original(*args)

            with patch.object(production, "branch", synchronize):
                result = self.run_jobs()
            self.assertIn("bundletool.jar", result[PLAY]["reason"])
            self.assertEqual(result[DIRECT]["reason"], "invalid_or_nonlocal_grant")
            self.assertNotEqual(result[PLAY]["job"], result[DIRECT]["job"])
            self.assertEqual(self.run_jobs()[PLAY]["reason"], "FileExistsError")
            for folder in self.output.iterdir():
                self.assertEqual(acceptance.reconcile(folder), "UNACCEPTED")

    def test_interruption_during_build(self):
        # Failure injection only. No SDK command or artifact is simulated as successful.
        paths = {k: "/unavailable/" + k for k in profile.tools()}
        with patch.object(profile, "tools", return_value=paths), patch.object(
                production.AndroidSDK, "compile", side_effect=InterruptedError):
            self.prepare(targets=[DIRECT])
            row = self.run_jobs()[DIRECT]
            self.assertEqual(row["reason"], "InterruptedError")
            self.assertEqual(acceptance.reconcile(self.output / row["job"]), "UNACCEPTED")
            self.assertFalse(list(self.output.rglob("manifest.json")))

    def test_installed_sdk_dual_build(self):
        branches = self.prepare()
        absent = [name for name, path in profile.tools().items() if not path]
        if absent:
            self.skipTest("real dual build unavailable: " + ", ".join(absent))
        self.assertTrue(all(branch["recipe"] for branch in branches.values()))
        result = self.run_jobs()
        for target, row in result.items():
            self.assertEqual(row["verdict"], "PASS", row)
            root = self.output / row["job"]
            self.assertEqual(acceptance.reconcile(root), "COMPLETE")
            self.assertEqual(row["signing"]["state"], Signing.TEST)
            self.assertEqual(production.digest(root / OUTPUTS[target]), row["artifact"])
            self.assertFalse(list(root.rglob("*.p12")))
        self.assertNotEqual(result[PLAY]["artifact"], result[DIRECT]["artifact"])
        self.assertEqual(self.run_jobs()[PLAY]["verdict"], "BLOCKED")
        (self.output / result[DIRECT]["job"] / OUTPUTS[DIRECT]).write_bytes(b"mutated")
        self.assertEqual(acceptance.reconcile(self.output / result[DIRECT]["job"]), "INCONSISTENT")
        self.assertEqual(acceptance.reconcile(self.output / result[PLAY]["job"]), "COMPLETE")
