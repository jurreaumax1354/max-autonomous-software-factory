"""Independent checks of the delivered local CLI artifacts, not engine certification."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from factory.core.models import Project, ProjectId
from factory.quality.contracts import RepairPolicy
from factory.runtime.local import LocalFactory, Objective
from factory.runtime.readiness import SCAFFOLDS
from factory.runtime.scaffolds import PROGRAMS
from tools.synthetic_factory import SyntheticPermission


class TierQualificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        cls.artifacts = {}

        def build(key):
            component = SCAFFOLDS[key]
            root = cls.root / component.tier.value
            root.mkdir()
            project = Project(ProjectId("qualification-fixture"), key, component.tier)
            job = LocalFactory(SyntheticPermission(root), RepairPolicy(0)).run(
                Objective(project, key), root)
            report = json.loads((job / "report.json").read_text(encoding="utf-8"))
            if not report["gate_a"] or report["operational_authorization_verified"]:
                raise AssertionError(f"unexpected local qualification result for {key}: {report}")
            return key, job / PROGRAMS[key].archive

        with ThreadPoolExecutor(max_workers=3) as pool:
            cls.artifacts = dict(pool.map(build, PROGRAMS))

    def run_cli(self, key, argument, cwd=None):
        result = subprocess.run(
            [sys.executable, "-I", str(self.artifacts[key]), str(argument)],
            cwd=cwd or self.root, timeout=5, text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def test_micro_affine_steps_and_negative_fraction(self):
        key = "unit-converter@1"
        self.assertEqual(float(self.run_cli(key, "-2.5")), 27.5)
        self.assertAlmostEqual(float(self.run_cli(key, "22.5"))
                               - float(self.run_cli(key, "12.5")), 18.0)

    def test_standard_progress_is_persistent_and_workspace_local(self):
        key = "progress-log@1"
        first, second = self.root / "progress-a", self.root / "progress-b"
        first.mkdir()
        second.mkdir()
        for _ in range(3):
            self.run_cli(key, "advance", first)
        self.assertEqual(self.run_cli(key, "status", first), "3")
        self.assertEqual(self.run_cli(key, "status", second), "0")
        database = sqlite3.connect((first / "progress.sqlite3").as_uri() + "?mode=ro", uri=True)
        try:
            self.assertEqual(database.execute("PRAGMA integrity_check").fetchone(), ("ok",))
        finally:
            database.close()

    def test_advanced_motion_respects_ground_and_axis_invariants(self):
        for step in (1, 3, 5, 17, 60):
            with self.subTest(step=step):
                position, velocity = self.run_cli("motion-lab@1", step).split(";vy=")
                x, y, z = map(int, position.split(","))
                self.assertEqual((x, z), (2 * step, -step))
                self.assertGreaterEqual(y, 0)
                self.assertLessEqual(int(velocity), 0)
                if step >= 4:
                    self.assertEqual((y, int(velocity)), (0, 0))

    def test_connected_local_sessions_do_not_mix_responses(self):
        messages = ("status", "ping", "ping", "status", "ping", "status")
        with ThreadPoolExecutor(max_workers=3) as pool:
            responses = list(pool.map(lambda arg: self.run_cli("loopback-relay@1", arg), messages))
        self.assertEqual(responses, ["ready", "pong", "pong", "ready", "pong", "ready"])

    def test_immersive_pose_replay_preserves_frame_continuity(self):
        key = "pose-replay@1"
        frames = [json.loads(self.run_cli(key, instant)) for instant in (0, 9, 10, 11, 20)]
        self.assertEqual(frames[2], [2, 4, 6])
        self.assertEqual(frames[0], [0, 0, 0])
        self.assertEqual(frames[-1], [4, 4, 8])
        for first, second in ((frames[1], frames[2]), (frames[2], frames[3])):
            self.assertTrue(all(0 <= b - a <= 0.61 for a, b in zip(first, second)))
