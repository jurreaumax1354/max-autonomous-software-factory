"""Local test grants only; integration inputs are the original U01 and U03 evidence."""
from copy import deepcopy
import os
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from factory.runtime import first_party_eligibility as policy
from factory.runtime.product_intake import register
from tools import consolidated_export as export
from test_web_production import REQUEST, HTML, BROWSER


class PolicyTests(unittest.TestCase):
    def test_closed_decision(self):
        for field in policy.decision():
            with self.subTest(field=field), self.assertRaises(ValueError):
                changed = policy.decision()
                del changed[field]
                policy.bind(changed, {"plan": {}})
        for extra in ({"synthetic": True}, {"distribution_authorized": 0},
                      {"distribution_authorized": True}, {"declared_owner": "other"},
                      {"destinations": {"web+pwa": "anything"}}, {"rights_reference": "fixture-only"}):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                policy.bind(policy.decision() | extra, {"plan": {}})

    def test_reserved_identity(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "source"
            source.mkdir()
            (source / "index.html").write_bytes(HTML)
            store = Path(tmp) / "store"
            row = register(store, source, REQUEST | {"product_id": "proof-world"})
            with self.assertRaisesRegex(ValueError, "reclassified"):
                export.prepare(store, "proof-world", row["audit_sha256"], source)


@unittest.skipUnless(os.getenv("PROOF_WORLD_EVIDENCE"), "original pinned Web evidence required")
class ExportTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        evidence = Path(os.environ["PROOF_WORLD_EVIDENCE"])
        self.store, self.source, prior = (copytree(evidence / k, root / k)
                                          for k in ("store", "source", "prior"))
        self.args = dict(eligibility=policy.decision(), prior_root=prior)
        self.output = root / "jobs"
        self.job = export.prepare(self.store, "proof-world",
            "28e649618d93c91dabd4c5e8eafcf4900267582486eb8e24b01c145252804c65",
            self.source, **self.args)
        job = self.job["branches"]["web"]
        self.folder = self.output / job
        self.provider = export.SyntheticProvider(self.output, job=job, project="max-games")

    def execute(self):
        return export.run(self.store, self.source, self.output, self.job,
                          {"web": self.provider}, **self.args)

    def test_prior_tampering(self):
        next(self.args["prior_root"].glob("*/site.zip")).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "prior Web"):
            self.execute()

    def test_selection_and_source_tampering(self):
        original = deepcopy(self.job)
        for key, value in (("contract", export.CONTRACT), ("branches", {"web": "old"}),
                           ("eligibility", None), ("pathway", "fixture"), ("delivery_authorized", True)):
            self.job = original | {key: value}
            with self.assertRaises(ValueError):
                self.execute()
        self.job = original
        (self.source / "index.html").write_bytes(HTML)
        with self.assertRaises(ValueError):
            self.execute()
        self.assertFalse(self.output.exists())

    def test_expired(self):
        self.provider.expired = True
        self.assertEqual(self.execute()["verdict"], "REJECTED")
        self.assertFalse((self.folder / "acceptance.json").exists())

    def test_interruption(self):
        with patch.object(export.web, "package", side_effect=InterruptedError):
            self.assertFalse(self.execute()["branches"]["web"]["local_pass"])
        self.assertFalse((self.folder / "manifest.json").exists())
        self.output = self.output.with_name("retry")
        with self.assertRaises(FileExistsError):
            self.execute()

    @unittest.skipUnless(BROWSER, "shared Chromium required")
    def test_revocation(self):
        from tools.proof_world_browser import qualify

        def withdraw(*args):
            evidence = qualify(*args)
            self.provider.revoked = True
            return evidence

        with patch("tools.proof_world_browser.qualify", withdraw):
            self.assertEqual(self.execute()["verdict"], "REJECTED")
        self.assertFalse((self.folder / "acceptance.json").exists())

    @unittest.skipUnless(BROWSER, "shared Chromium required")
    def test_binding_restart_and_corruption(self):
        result = self.execute()
        self.assertEqual(result["verdict"], "PARTIAL")
        self.assertTrue(result["branches"]["web"]["local_pass"])
        self.assertFalse(result["delivery_accepted"])
        pin = export.digest(self.output / "index.json")
        args = self.store, self.source, self.output, pin
        self.assertEqual(export.reconcile(*args), result)
        with self.assertRaises(FileExistsError):
            self.execute()
        (self.folder / "site.zip").write_bytes(b"changed")
        self.assertEqual(export.reconcile(*args)["verdict"], "QUARANTINED")
