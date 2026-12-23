"""Offline diagnostic fixtures. No executable or credential is provisioned."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools import native_workers as workers
from factory.runtime import android_profile as android, ios_profile as ios


class WorkerTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.host = {"os": "Linux", "disk_1gib": True, "tools": {"gradle": {"status": "MISSING"}}}
        self.release = self.root / "release"
        self.release.write_text('JAVA_VERSION="17.0.2"')
        for folder, line in (("platform", "AndroidVersion.ApiLevel=35"), ("build", "Pkg.Revision=35.0.0")):
            (self.root / folder).mkdir()
            (self.root / folder / "source.properties").write_text(line)

    def assess(self, missing=None):
        paths = {name: str(self.root / "bin" / name) if name != missing else None
                 for name in android.tools()}
        with (patch.object(android, "tools", return_value=paths),
              patch.object(android, "BUILD", self.root / "build"),
              patch.object(android, "SDK", self.root / "platform/android.jar")):
            return workers.android_inventory(self.host)["targets"]

    def test_independent_tools_and_no_clearance(self):
        for missing, blocked, present in (("zipalign", android.DIRECT, android.PLAY),
                                          ("bundletool.jar", android.PLAY, android.DIRECT)):
            rows = self.assess(missing)
            self.assertEqual(rows[blocked]["missing"], [missing])
            self.assertEqual(rows[present]["prerequisites"], "PRESENT_UNQUALIFIED")
            self.assertEqual(rows[present]["manufacturing"], "BLOCKED")
            self.assertIsNone(rows[present]["artifact_sha256"])

    def test_unverified_jdk_and_sdk(self):
        for invalid in ("JAVA_VERSION=21", "JAVA_VERSION=17-ea", "JAVA_VERSION=17\nJAVA_VERSION=18"):
            self.release.write_text(invalid)
            self.assertEqual(self.assess()[android.DIRECT]["prerequisites"], "BLOCKED")
        self.release.write_text("JAVA_VERSION=17")
        (self.root / "platform/source.properties").write_text("AndroidVersion.ApiLevel=34")
        self.assertEqual(self.assess()[android.PLAY]["prerequisites"], "BLOCKED")

    def test_numeric_xcode_is_not_release_attestation(self):
        candidate = {"developer": str(ios.DEVELOPER), "version": "20.0", "stability_verified": False}
        with (patch.object(ios, "tools", return_value=[]),
              patch.object(ios, "installed_xcode", return_value=candidate)):
            result = workers.apple_inventory(self.host)
        self.assertIsNone(result["selected"])
        for source in ios.SOURCES:
            self.assertEqual(result["by_source"][source]["manufacturing"], "BLOCKED")

    def test_catalog_mutation_fails_closed(self):
        with patch.object(android, "PIN", "0"*64), self.assertRaises(ValueError):
            self.assess()
        with patch.object(ios, "PIN", "0"*64), self.assertRaises(ValueError):
            workers.apple_inventory(self.host)

    def test_untrusted_prior_index(self):
        (self.root / "jobs").mkdir()
        (self.root / "jobs/index.json").write_text('{"verdict":"COMPLETE"}')
        with self.assertRaises(ValueError):
            workers.prior_run(self.root, "0"*64)
