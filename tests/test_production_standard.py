"""Exercise the Standard product as independent CLI processes."""

from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import zipapp

from factory.runtime.scaffolds import Case, Scaffold
from factory.runtime.tier_standard import build_program


class StandardProductionTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        source = self.root / "source"
        source.mkdir()
        program = build_program(Scaffold, Case)
        (source / "__main__.py").write_text(program.source, encoding="utf-8")
        (source / "about.txt").write_text(program.asset, encoding="utf-8")
        self.archive = self.root / program.archive
        zipapp.create_archive(source, self.archive)

    def run_quest(self, action, status=0):
        result = subprocess.run(
            [sys.executable, str(self.archive), action], cwd=self.root,
            text=True, capture_output=True, timeout=5,
        )
        self.assertEqual(result.returncode, status, result.stderr)
        return result.stdout.strip()

    def test_deterministic_progression_and_completion_survive_restarts(self):
        self.assertEqual(self.run_quest("status"), "level=1 points=0 state=in-progress")
        expected = ((1, 1), (2, 0), (2, 1), (2, 2), (3, 0), (3, 1),
                    (3, 2), (3, 3), (3, 4), (4, 0), (4, 0))
        for level, points in expected:
            with self.subTest(level=level, points=points):
                state = "complete" if level == 4 else "in-progress"
                self.assertEqual(self.run_quest("practice"),
                                 f"level={level} points={points} state={state}")
        self.assertEqual(self.run_quest("status"), "level=4 points=0 state=complete")

    def test_explicit_checkpoint_recovers_from_missing_save(self):
        self.assertEqual(self.run_quest("restore", status=2), "save rejected")
        expected = self.run_quest("practice")
        self.assertEqual(self.run_quest("checkpoint"), expected)
        self.assertNotEqual(self.run_quest("practice"), expected)
        (self.root / "quest.sqlite3").unlink()
        self.assertEqual(self.run_quest("restore"), expected)
        self.assertEqual(self.run_quest("status"), expected)

    def test_malformed_or_unsupported_checkpoint_preserves_current_save(self):
        expected = self.run_quest("practice")
        checkpoint = self.root / "quest-checkpoint.json"
        for payload in (
            "not json",
            json.dumps({"version": 2, "level": 1, "points": 0}),
            json.dumps({"version": 1, "level": 4, "points": 1}),
            json.dumps({"version": 1, "level": 1, "points": True}),
        ):
            with self.subTest(payload=payload):
                checkpoint.write_text(payload, encoding="utf-8")
                self.assertEqual(self.run_quest("restore", status=2), "save rejected")
                self.assertEqual(self.run_quest("status"), expected)

    def test_future_schema_is_rejected_without_mutation(self):
        self.run_quest("practice")
        database = self.root / "quest.sqlite3"
        with closing(sqlite3.connect(database)) as db, db:
            db.execute("PRAGMA user_version = 2")
        original = database.read_bytes()
        self.assertEqual(self.run_quest("practice", status=2), "save rejected")
        self.assertEqual(database.read_bytes(), original)

    def test_invalid_persisted_state_is_rejected_without_resetting_save(self):
        self.run_quest("practice")
        database = self.root / "quest.sqlite3"
        with closing(sqlite3.connect(database)) as db, db:
            db.execute("UPDATE progress SET level = 3, points = 5")
        original = database.read_bytes()
        self.assertEqual(self.run_quest("status", status=2), "save rejected")
        self.assertEqual(database.read_bytes(), original)
