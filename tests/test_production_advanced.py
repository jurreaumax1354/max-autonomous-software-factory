"""Behavioral checks of the Advanced headless simulator and packaged CLI."""

from dataclasses import FrozenInstanceError
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipapp import create_archive

from factory.runtime.scaffolds import Case, Scaffold
from factory.runtime.tier_advanced import build_program


class AdvancedProductionTests(unittest.TestCase):
    def setUp(self):
        self.program = build_program(Scaffold, Case)
        self.api = {"__name__": "advanced_fixture"}
        exec(self.program.source, self.api)
        self.data = json.loads(self.program.asset)

    def test_scene_asset_reference_boundary_and_version_validation(self):
        for field, value in (("asset", "unregistered"), ("position", [True, 6, 2]),
                             ("position", [12, 6, 2]), ("size", [0, 1, 1])):
            with self.subTest(field=field, value=value):
                original = self.data["entities"][1][field]
                self.data["entities"][1][field] = value
                with self.assertRaises(ValueError):
                    self.api["load_scene"](self.data)
                self.data["entities"][1][field] = original
        self.data["version"] = 2
        with self.assertRaisesRegex(ValueError, "schema"):
            self.api["load_scene"](self.data)

    def test_animation_collision_and_frame_delivery_from_zero_through_completion(self):
        class Collector:
            def __init__(self):
                self.frames = []

            def present(self, scene, frame):
                self.frames.append(frame)
                self.assets = scene.assets

        collector = Collector()
        scene = self.api["load_scene"](self.data)
        self.api["simulate"](scene, 8, collector)
        self.assertEqual([frame.tick for frame in collector.frames], list(range(9)))
        survey = [next(entity for entity in frame.entities if entity.id == "survey")
                  for frame in collector.frames]
        self.assertEqual([survey[i].animation for i in (0, 1, 3)], ["idle", "airborne", "stride"])
        self.assertEqual(survey[3].position, (5, 2, 2))
        self.assertEqual(survey[-1].position, (10, 0, 2))
        self.assertEqual(collector.assets[1], ("probe", "box", "#ffaa44"))
        with self.assertRaises(FrozenInstanceError):
            survey[0].position = (0, 0, 0)

    def test_fast_fall_cannot_tunnel_through_deck(self):
        self.data["entities"][1]["position"] = [2, 4, 2]
        self.data["entities"][1]["velocity"] = [0, -4, 0]
        scene = self.api["load_scene"](self.data)
        result = self.api["simulate"](scene, 1)
        survey = next(entity for entity in result.entities if entity.id == "survey")
        self.assertEqual((survey.position, survey.velocity, survey.animation),
                         ((2, 2, 2), (0, 0, 0), "landed"))
        self.data["entities"].reverse()
        self.assertEqual(result, self.api["simulate"](self.api["load_scene"](self.data), 1))

    def test_packaged_asset_validation_and_deterministic_command_output(self):
        with TemporaryDirectory() as raw:
            root = Path(raw)
            source = root / "source"
            source.mkdir()
            (source / "__main__.py").write_text(self.program.source, encoding="utf-8")
            asset = source / "about.txt"
            asset.write_text(self.program.asset, encoding="utf-8")
            archive = root / self.program.archive

            def run(*args):
                return subprocess.run([sys.executable, "-I", str(archive), *args], cwd=root,
                                      capture_output=True, text=True, timeout=5)

            create_archive(source, archive)
            for case in self.program.cases:
                result = run(*case.args)
                self.assertEqual((result.returncode, result.stdout.strip()), (case.status, case.stdout))
            first, second = run("simulate", "120"), run("simulate", "120")
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(first.stdout, second.stdout)
            profiled = run("profile", "120")
            self.assertEqual(profiled.returncode, 0, profiled.stderr)
            data = json.loads(profiled.stdout)
            self.assertGreater(data.pop("elapsed_ns"), 0)
            self.assertEqual(data, json.loads(first.stdout))
            self.data["entities"][0]["asset"] = "missing"
            asset.write_text(json.dumps(self.data), encoding="utf-8")
            create_archive(source, archive)
            rejected = run("simulate", "1")
            self.assertEqual(rejected.returncode, 2)
            self.assertIn("unknown asset", rejected.stderr)
