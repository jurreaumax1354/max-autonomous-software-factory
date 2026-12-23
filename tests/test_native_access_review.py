"""Readback tests against the retained evidence, never an SDK or execution authority."""
import json
import os
from pathlib import Path
import unittest

from tools.native_access_review import read_archive, reconcile, REPORTS


@unittest.skipUnless(os.getenv("NATIVE_PREFLIGHT_ARCHIVE"), "requires pinned preflight archive")
class NativeAccessReviewTests(unittest.TestCase):
    def setUp(self):
        self.raw = Path(os.environ["NATIVE_PREFLIGHT_ARCHIVE"]).read_bytes()
        self.files = read_archive(self.raw)

    def test_preflight_is_not_access(self):
        registry = reconcile(self.files)
        previous = json.loads(self.files["registry21.json"])
        for target in REPORTS:
            row = registry["targets"][target]
            self.assertFalse(row["execution_authorized"] or row["destination_qualified"])
            self.assertIsNone(row["artifact_sha256"])
        for target in ("web", "web+pwa"):
            self.assertEqual(previous["targets"][target], registry["targets"][target])

    def test_archive_and_log_substitution(self):
        with self.assertRaisesRegex(ValueError, "unexpected preflight"):
            read_archive(self.raw + b"x")
        self.files["google-play21.log"] = self.files["android-direct21.log"]
        with self.assertRaisesRegex(ValueError, "log mismatch"):
            reconcile(self.files)

    def test_discovery_lineage_and_observation_are_both_required(self):
        name = "apple-existing-worker-discovery.json"
        for key in ("lineage", "finding"):
            evidence = json.loads(self.files[name])
            evidence[key] = "changed"
            with self.assertRaisesRegex(ValueError, "discovery mismatch"):
                reconcile({**self.files, name: json.dumps(evidence).encode()})

    def test_cannot_promote_observation_to_worker_approval(self):
        name = REPORTS["android-direct"] + ".json"
        row = json.loads(self.files[name])
        row["observation"]["worker_authenticated"] = True
        self.files[name] = json.dumps(row).encode()
        with self.assertRaisesRegex(ValueError, "unexpected preflight state"):
            reconcile(self.files)
