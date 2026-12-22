"""Behavioral qualification of the bundled offline immersive program."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import types
import unittest
from zipfile import ZipFile

from factory.runtime.scaffolds import Case, Scaffold
from factory.runtime.tier_immersive import build_program


class ImmersiveProductionTests(unittest.TestCase):
    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.cwd = Path(workspace.name)
        self.program = build_program(Scaffold, Case)
        self.archive = self.cwd / self.program.archive
        self.write_archive(self.program.asset)

    def write_archive(self, asset):
        with ZipFile(self.archive, "w") as package:
            package.writestr("__main__.py", self.program.source)
            package.writestr("about.txt", asset)

    def execute(self, *args):
        return subprocess.run([sys.executable, "-I", str(self.archive), *args], cwd=self.cwd,
                              capture_output=True, text=True, timeout=5)

    def output(self, *args):
        result = self.execute(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_archive_acceptance_vectors(self):
        for case in self.program.cases:
            with self.subTest(args=case.args):
                result = self.execute(*case.args)
                self.assertEqual((result.returncode, result.stdout.strip()), (case.status, case.stdout))

    def test_short_arc_and_position_continuity_across_keyframe(self):
        samples = [self.output("sample", str(ms)) for ms in (49, 50, 51, 99, 100, 101)]
        self.assertEqual([row["heading_deg"] for row in samples[:3]], [359.8, 0, 0.2])
        self.assertEqual([row["xyz_mm"] for row in samples[3:]],
                         [[990, 0, 0], [1000, 0, 0], [1000, 0, 10]])

    def test_rejects_invalid_schema_motion_and_timing(self):
        for field, value, reason in (
            ("ms", 0, "timestamps"),
            ("ms", 101, "timestamps"),
            ("xyz_mm", [100000, 0, 0], "position"),
            ("xyz_mm", [float("nan"), 0, 0], "position"),
            ("heading_deg", 360, "heading"),
            ("heading_deg", True, "heading"),
        ):
            with self.subTest(field=field, value=value):
                scene = json.loads(self.program.asset)
                scene["frames"][1][field] = value
                self.write_archive(json.dumps(scene))
                result = self.execute("validate")
                self.assertEqual((result.returncode, result.stdout), (2, ""))
                self.assertIn(reason, result.stderr)
        scene = json.loads(self.program.asset)
        scene["schema"] = True
        self.write_archive(json.dumps(scene))
        self.assertIn("unsupported scene schema", self.execute("validate").stderr)

    def test_scenario_recovery_matches_clean_replay_and_is_bounded(self):
        args = ("--role", "operator", "scenario")
        clean = self.output(*args)
        recovered = self.output(*args, "--fault-ms", "100")
        self.assertEqual(clean["final"], recovered["final"])
        self.assertEqual(clean["recoveries"], 0)
        self.assertEqual(recovered["recoveries"], 1)
        self.assertEqual([entry["event"] for entry in recovered["audit"]],
                         ["sample_retry", "scenario_complete"])
        self.assertEqual(self.execute(*args, "--fault-ms", "88").returncode, 2)
        denied = self.execute("scenario")
        self.assertEqual((denied.returncode, denied.stdout), (2, ""))
        self.assertIn("synthetic operator role", denied.stderr)

    def test_pose_source_contract_applies_continuity_to_alternate_source(self):
        product = types.ModuleType("immersive_product")
        sys.modules[product.__name__] = product
        self.addCleanup(sys.modules.pop, product.__name__)
        exec(self.program.source, vars(product))

        class LocalProbe:
            def __init__(self, frames):
                self._frames = frames

            def frames(self):
                return self._frames

        first = product.Pose(0, (0, 0, 0), 270)
        last = product.Pose(20, (20, 0, 0), 290)
        scene = product.assemble_scene("probe", 50, 2, LocalProbe((first, last)))
        self.assertEqual(scene.at(10), product.Pose(10, (10, 0, 0), 280))
        with self.assertRaisesRegex(ValueError, "discontinuous pose timestamps"):
            product.assemble_scene("probe", 50, 2, LocalProbe((last, first)))
        with self.assertRaisesRegex(ValueError, "requires 2"):
            product.assemble_scene("probe", 50, 2, LocalProbe(()))

    def test_reports_bounded_offline_measurements(self):
        result = self.output("measure", "--samples", "10")
        self.assertEqual((result["samples"], result["frame_count"], result["runtime"]), (10, 3, "offline"))
        self.assertGreater(result["elapsed_ns"], 0)
        self.assertEqual(self.execute("measure", "--samples", "101").returncode, 2)
