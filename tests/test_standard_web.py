"""Verify reproducible local sample packages and Tier 1 isolation."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from tools.standard_web import build


class StandardBuilds(unittest.TestCase):
    def test_two_profiles_reproduce_and_remain_distinct(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ('focus', 'pattern'):
                artifacts={}
                for profile in ('review','candidate'):
                    first=build(name, profile, root/(name+profile+'1'))
                    second=build(name, profile, root/(name+profile+'2'))
                    self.assertEqual(first['artifact'],second['artifact'])
                    self.assertEqual(first['factoryTier'],2)
                    self.assertIsNone(first['governorDecisionId'])
                    self.assertEqual(first['qualification'],'NOT_VERIFIED')
                    artifact=root/(name+profile+'1')/'site.zip'
                    self.assertEqual(hashlib.sha256(artifact.read_bytes()).hexdigest(),first['artifact']['sha256'])
                    with ZipFile(artifact) as archive:
                        self.assertEqual(set(archive.namelist()),{'index.html','app.js','store.js','style.css','build.json'})
                    artifacts[profile]=first['artifact']['sha256']
                self.assertNotEqual(artifacts['review'],artifacts['candidate'])

    def test_unknown_scope_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError): build('portal-runner','review',Path(temp)/'x')
            with self.assertRaises(ValueError): build('focus','production',Path(temp)/'y')
