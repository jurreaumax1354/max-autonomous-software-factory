"""Synthetic source trees; only the trusted host probes run commands."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from factory.runtime import execution_plan, production_catalog, toolchains
from factory.runtime.engines import detect
from factory.runtime.product_intake import TARGETS, _digest, register
from factory.runtime.production_catalog import PIN, catalog, resolve, verify_catalog
from factory.runtime.source_snapshot import inspect_with_contents

REQUEST = {
    "contract": "product-intake/v1", "product_id": "synthetic", "product_name": "Offline",
    "product_type": "micro-app", "product_version": "1", "owner": "fixture",
    "project_id": "sample", "repository": "fixture/source", "rights_reference": "test-only",
    "targets": ["web"],
}
FLUTTER = {
    "pubspec.yaml": "name: sample\nenvironment:\n  flutter: 3.50.2\ndependencies:\n  flutter:\n    sdk: flutter\n",
    "lib/main.dart": "void main() {}",
}
ANDROID = {"app/src/main/AndroidManifest.xml": "<manifest/>", "app/build.gradle": "plugins {}",
           "app/src/main/Main.kt": "class Main"}
IOS = {"Sample.xcodeproj/project.pbxproj": "PBXNativeTarget", "App.swift": "struct App {}"}


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "input"
        self.store = self.root / "records"

    def write(self, files):
        for name, text in files.items():
            path = self.source / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text(text)

    def engine(self, files):
        self.write(files)
        return detect(*inspect_with_contents(self.source), [])

    def prepare(self, files, **changes):
        self.write(files)
        record = register(self.store, self.source, REQUEST | changes)
        return self.store, REQUEST["product_id"], record["audit_sha256"], self.source

    def test_flutter_with_native_wrapper(self):
        engine = self.engine(FLUTTER | {"android/" + k: v for k, v in ANDROID.items()})
        self.assertEqual(engine["selected"]["family"], "flutter")
        self.assertEqual(engine["selected"]["version"], "3.50.2")
        self.assertTrue(engine["native_sources"])
        self.assertIn("missing pubspec.lock", engine["blockers"])

    def test_react_vite_and_no_script_execution(self):
        deps = {"dependencies": {"react": "19.2.0", "vite": "8.3.5"}}
        marker = self.root / "ran"
        product = deps | {"scripts": {"build": f"touch {marker}"}}
        lock = {"packages": {"": deps, "node_modules/react": {"version": "19.2.0"},
                             "node_modules/vite": {"version": "8.3.5"}}}
        engine = self.engine({"index.html": "<main/>", "package.json": json.dumps(product),
                              "package-lock.json": json.dumps(lock)})
        self.assertEqual(engine["selected"]["family"], "react-vite")
        self.assertEqual(engine["selected"]["version"], "8.3.5")
        self.assertIn("unrecognized Vite build configuration", engine["blockers"])
        self.assertFalse(marker.exists())

    def test_android_without_recipe(self):
        engine = self.engine(ANDROID)
        self.assertEqual(engine["selected"]["family"], "android")
        branch = resolve(catalog(), engine, "google-play", toolchains.probe())
        self.assertIsNone(branch["recipe"])
        self.assertEqual(branch["state"], "ADAPTER_INCOMPATIBLE")

    def test_ios(self):
        self.assertEqual(self.engine(IOS)["selected"]["family"], "ios")

    def test_unknown(self):
        result = execution_plan.discover(*self.prepare({"main.py": "pass"}))
        self.assertIn("unknown engine", result["plan"]["engine"]["blockers"])
        self.assertIsNone(result["plan"]["destinations"]["web"]["recipe"])

    def test_conflict(self):
        engine = self.engine(ANDROID | IOS)
        self.assertIsNone(engine["selected"])
        self.assertIn("conflicting engines", engine["blockers"])

    def test_malformed_manifest(self):
        with self.assertRaises(ValueError):
            self.engine({"index.html": "<main/>", "package.json": "{"})

    def test_unsupported_version(self):
        engine = self.engine(FLUTTER | {"pubspec.yaml": FLUTTER["pubspec.yaml"].replace("3.50.2", "0.1.2")})
        result = resolve(catalog(), engine, "web", toolchains.probe())
        self.assertIn("unsupported or unknown engine version", result["blockers"])
        self.assertIsNone(result["recipe"])

    def test_integrity_and_revisions(self):
        args = self.prepare({"index.html": "<main/>"})
        original = execution_plan.discover(*args)
        for section, name in (("adapters", "web"), ("recipes", "static-web")):
            data = catalog()
            data[section][name]["version"] = "1.0.1"
            with patch.object(production_catalog, "catalog", return_value=data):
                with self.assertRaisesRegex(ValueError, "integrity"):
                    execution_plan.discover(*args)
                with patch.object(production_catalog, "PIN", _digest(data)):
                    changed = execution_plan.discover(*args)
                    self.assertNotEqual(original["sha256"], changed["sha256"])
        data = catalog()
        data["adapters"]["web"]["destination"] = "android-direct"
        with self.assertRaisesRegex(ValueError, "invalid adapter"):
            verify_catalog(data, _digest(data))

    def test_missing_and_unsupported(self):
        data = catalog()
        verify_catalog(data, PIN)
        engine = self.engine({"index.html": "<main/>"})
        host = toolchains.probe()
        self.assertIsNone(resolve(data, engine, "android-direct", host)["recipe"])
        del data["recipes"]["static-web"]
        with patch.object(production_catalog, "PIN", _digest(data)):
            self.assertIsNone(resolve(data, engine, "web", host)["recipe"])
        del data["adapters"]["web"]
        with patch.object(production_catalog, "PIN", _digest(data)):
            self.assertEqual(resolve(data, engine, "web", host)["state"], "ADAPTER_NOT_FOUND")

    def test_web_and_incompatible_host(self):
        engine = self.engine({"index.html": "<main/>"})
        host = toolchains.probe()
        branch = resolve(catalog(), engine, "web", host)
        self.assertEqual(branch["recipe"]["engine"], "static-web")
        self.assertEqual(branch["state"], "ADAPTER_DISCOVERED")
        self.assertFalse(branch["adapter"]["connected"])
        host["tools"]["python"]["version"] = "2.7.0"
        self.assertIsNone(resolve(catalog(), engine, "web", host)["recipe"])

    def test_real_probe(self):
        host = toolchains.probe()
        self.assertEqual(host["tools"]["python"]["status"], "READY")
        if host["os"] == "Linux":
            self.assertEqual(toolchains.compatibility(host, ["Darwin"], {"xcodebuild": None}),
                             "INCOMPATIBLE")
        self.assertIn("android-sdk", host["tools"])

    def test_probe_failure(self):
        with patch.object(toolchains.shutil, "which", return_value=None):
            self.assertEqual(toolchains.probe()["tools"]["xcodebuild"]["status"], "MISSING")
        with patch.object(toolchains.shutil, "which", return_value="/usr/bin/node"):
            for error in (subprocess.TimeoutExpired("node", 2), OSError()):
                with patch.object(subprocess, "run", side_effect=error):
                    self.assertEqual(toolchains._probe("node")["status"], "NOT_PROBED")
            with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, b"??")):
                self.assertEqual(toolchains._probe("node")["status"], "PARTIAL")

    def test_parallel_planning(self):
        args = self.prepare({"index.html": "<main/>"}, targets=list(TARGETS))
        original = (self.store / "synthetic/00000001.json").read_bytes()
        result = execution_plan.discover(*args)
        plan = result["plan"]
        self.assertFalse(plan["execution_authorized"])
        self.assertEqual(set(plan["destinations"]), set(TARGETS))
        seen = set()
        roots = set()
        for task in plan["tasks"]:
            self.assertFalse(task["dispatchable"])
            self.assertTrue(set(task["depends_on"]) <= seen)
            self.assertNotIn(task["id"], seen)
            seen.add(task["id"])
            roots.add(task["workspace"])
            if task["stage"] == "prepare":
                if task["target"] == "web+pwa":
                    self.assertTrue(task["depends_on"][1].endswith("/web/package"))
                else:
                    self.assertEqual(task["depends_on"], [plan["tasks"][0]["id"]])
        self.assertEqual(len(roots), 6)
        self.assertEqual(original, (self.store / "synthetic/00000001.json").read_bytes())
        self.assertEqual(result["sha256"], _digest(plan))

    def test_restart_and_mutation(self):
        args = self.prepare({"index.html": "<main/>"})
        expected = execution_plan.discover(*args)["sha256"]
        command = [sys.executable, "-m", "factory.runtime.execution_plan", *args, "--expect", expected]
        self.assertEqual(json.loads(subprocess.check_output(command))["sha256"], expected)
        self.write({"index.html": "changed"})
        with self.assertRaisesRegex(ValueError, "pinned"):
            execution_plan.discover(*args)
        new_args = self.prepare({})
        self.assertNotEqual(execution_plan.discover(*new_args)["sha256"], expected)
        with self.assertRaises(ValueError):
            execution_plan.discover(*args)

    def test_no_static_fallback(self):
        for additional in ({"main.py": "pass"}, {"project.godot": "unknown"}):
            with self.subTest(additional=additional):
                engine = self.engine({"index.html": "<main/>"} | additional)
                self.assertIsNone(engine["selected"])
                for name in additional:
                    (self.source / name).unlink()
        result = execution_plan.discover(*self.prepare({}, engine=["custom"]))
        self.assertIsNone(result["plan"]["destinations"]["web"]["recipe"])

    def test_missing_sdk_and_pwa_tool(self):
        host = toolchains.probe()
        host["tools"]["android-sdk"] = {"status": "MISSING"}
        host["tools"]["lighthouse"] = {"status": "MISSING"}
        self.assertEqual(toolchains.compatibility(host, [host["os"]], {"android-sdk": None}), "MISSING")
        engine = self.engine({"index.html": "<main/>"})
        pwa = resolve(catalog(), engine, "web+pwa", host)
        self.assertEqual(pwa["state"], "ADAPTER_INCOMPATIBLE")
        self.assertEqual(pwa["toolchain"], "MISSING")

    def test_marker_only_engines(self):
        for family, files in (
            ("godot", {"project.godot": "[application]", "main.gd": "extends Node"}),
            ("unity", {"ProjectSettings/ProjectVersion.txt": "m_EditorVersion: 2022.3", "Game.cs": "class Game {}"}),
            ("unreal", {"Example.uproject": '{"EngineAssociation":"5.4"}', "Game.cpp": "int main() {}"}),
        ):
            with self.subTest(family=family):
                engine = self.engine(files)
                self.assertEqual(engine["selected"]["family"], family)
                self.assertFalse(engine["verified"])
                self.assertIsNone(resolve(catalog(), engine, "web", toolchains.probe())["recipe"])
                for name in files:
                    (self.source / name).unlink()
