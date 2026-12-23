"""Synthetic fixture, no signing or external endpoint."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from factory.runtime.product_intake import _digest
from tools.bridge_handoff import SyntheticHandoff


class HandoffTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "bridge.db"
        archive, manifest = b"test artifact", b"test manifest"
        from factory.runtime.acceptance import _hash
        binding = dict(target="web", provider="synthetic-factory-provider", job="job", product="game",
                       version="1", plan="plan", artifact_sha256=_hash(archive), manifest_sha256=_hash(manifest))
        scope = dict(destination="web", platform="web", package_sha256=_hash(archive), product_id="game",
                     release_candidate="1", build_id="plan", job_id="job")
        handoff = dict(candidate=scope, authorized=False, transferred=False, accepted=False,
                       manifest_sha256=_hash(manifest))
        candidate = dict(contract="factory-bridge-review/v1", grant_reusable=False, synthetic_authorization=True,
                         binding=binding, binding_sha256=_digest(binding), handoff=handoff)
        self.inputs = candidate, archive, manifest
        self.fixture = self.open()
        self.access = self.fixture.fixture_access()

    def open(self, target="web"):
        return SyntheticHandoff(self.path, target, _digest(self.inputs[0]))

    def test_scope(self):
        candidate, artifact, manifest = self.inputs
        for args in [(candidate | {"grant_reusable": True}, artifact, manifest),
                     (candidate, b"other", manifest), (candidate, artifact, b"other")]:
            with self.assertRaises(ValueError):
                self.fixture.submit(self.access, *args)
        other = self.open("web+pwa")
        with self.assertRaises(ValueError):
            other.submit(other.fixture_access(), *self.inputs)

    def test_cross_fixture_and_revoked_capability(self):
        with self.assertRaises(PermissionError):
            self.fixture.submit(self.open().fixture_access(), *self.inputs)
        self.fixture.revoke()
        with self.assertRaises(PermissionError):
            self.fixture.submit(self.access, *self.inputs)

    def test_receipt_tampering_and_expiration(self):
        receipt = self.fixture.submit(self.access, *self.inputs)
        for field in receipt:
            with self.assertRaises(ValueError):
                self.fixture.verify(self.access, *self.inputs, receipt | {field: None})
        with patch("tools.bridge_handoff.time", return_value=receipt["expires"]), self.assertRaises(ValueError):
            self.fixture.verify(self.access, *self.inputs, receipt)

    def test_rejection_survives_restart(self):
        receipt = self.fixture.submit(self.access, *self.inputs, scenario="rejected")
        other = self.open()
        self.assertEqual(other.verify(other.fixture_access(), *self.inputs, receipt), "rejected")
        with self.assertRaises(ValueError):
            other.submit(other.fixture_access(), *self.inputs)

    def test_unknown_not_retried(self):
        self.fixture.submit(self.access, *self.inputs, scenario="unknown")
        with self.assertRaises(ValueError):
            self.fixture.submit(self.access, *self.inputs)

    def test_superseded_and_exhausted_retry(self):
        first, second = [self.fixture.submit(self.access, *self.inputs, scenario="not_delivered") for _ in range(2)]
        self.assertEqual(first["id"], second["id"])
        with self.assertRaises(ValueError):
            self.fixture.verify(self.access, *self.inputs, first)
        with self.assertRaises(ValueError):
            self.fixture.submit(self.access, *self.inputs)

    def test_concurrent_duplicate(self):
        def submit(_):
            other = self.open()
            try:
                return other.submit(other.fixture_access(), *self.inputs)
            except ValueError:
                return None
        with ThreadPoolExecutor(2) as pool:
            winner, = filter(None, pool.map(submit, range(2)))
        self.assertEqual(self.fixture.verify(self.access, *self.inputs, winner), "accepted")
