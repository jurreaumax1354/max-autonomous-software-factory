"""Exercise the promoted products concurrently through the existing control plane."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from factory.core.models import ProductionTier
from factory.runtime.local import build_archive, digest
from tools.five_tier_qualification import PRODUCTS, qualify, read_job


class FiveTierProductionTests(unittest.TestCase):
    def test_concurrent_cross_tier_jobs_preserve_identity_authority_and_delivery(self):
        with TemporaryDirectory() as directory:
            root = Path(directory) / "run"
            report = qualify(root)
            self.assertEqual(report["concurrent_job_count"], 6)
            products = report["tiers"]
            self.assertEqual({row["scaffold"] for row in products}, set(PRODUCTS))
            self.assertEqual({row["tier"] for row in products},
                             {tier.value for tier in ProductionTier})
            identities = {key for row in products for key in (row["job_id"], row["rebuild_job_id"])}
            self.assertEqual(len(identities), 10)
            for row in products:
                with self.subTest(tier=row["tier"]):
                    self.assertTrue(row["gate_a"])
                    self.assertFalse(row["gate_b"])
                    product = root / row["artifact"]["path"]
                    self.assertEqual(digest(product), row["artifact"]["sha256"])
                    self.assertEqual(len(row["requirements"]), 11)
                    self.assertEqual(row["requirements"]["Platform"]["result"], "BLOCKED")
                    self.assertEqual(row["requirements"]["Gate B"]["result"], "BLOCKED")
            controls = report["failure_controls"]
            self.assertEqual(controls["denied"]["states"]["inventory"], "passed")
            self.assertEqual(controls["denied"]["states"]["build"], "blocked")
            self.assertEqual(controls["repaired"]["repairs"], 1)

            # Changing an assignment's preceding decision must invalidate the
            # recorded chain even if the report also contains its new checksum.
            audit = root / products[0]["audit"]["path"]
            rows = [json.loads(line) for line in audit.read_text().splitlines()]
            decision = next(row for row in rows if row["event"] == "authorization")
            decision["allowed"] = False
            audit.write_text("".join(json.dumps(row) + "\n" for row in rows))
            path = audit.with_name("report.json")
            job = json.loads(path.read_text())
            job["audit_sha256"] = digest(audit)
            path.write_text(json.dumps(job))
            with self.assertRaisesRegex(ValueError, "pre-action"):
                read_job(audit.parent)

    def test_archive_ignores_filesystem_metadata(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("__main__.py", "about.txt"):
                (root / name).write_text("pass\n")
                os.utime(root / name, (1_200_000_000, 1_200_000_000))
            build_archive(root, root / "first.pyz")
            for name in ("__main__.py", "about.txt"):
                os.utime(root / name, (1_750_000_000, 1_750_000_000))
                (root / name).chmod(0o700)
            build_archive(root, root / "second.pyz")
            self.assertEqual(digest(root / "first.pyz"), digest(root / "second.pyz"))
