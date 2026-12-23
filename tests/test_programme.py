"""Factory programme integration tests. All products and permissions synthetic."""
import json
from threading import Barrier
import unittest
from unittest.mock import patch

import test_consolidated_export as fixture
from factory.runtime.local import digest
from factory.runtime.native_capability import inventory
from factory.runtime.product_intake import _digest
from tools import consolidated_export as export
from tools.programme import review


class ProgrammeTests(unittest.TestCase):
    setUp = fixture.ConsolidatedTests.setUp
    prepare = fixture.ConsolidatedTests.prepare
    execute = fixture.ConsolidatedTests.execute

    def test_native_descriptor_not_execution(self):
        entry = {"contract": "native-capability/v1", "name": "MGR", "version": "0.0.1",
                 "destinations": ["web"], "capabilities": ["runtime"]}
        pairs = [(entry, _digest(entry))]
        rows = inventory("web", pairs)
        self.assertEqual(len(rows), 9)
        self.assertEqual([r["operation"] for r in rows["MGR"] if r["matches"]], ["runtime"])
        self.assertFalse(any(r["executable"] for r in rows["MGR"]))
        self.assertFalse(any(r["matches"] for r in inventory("google-play", pairs)["MGR"]))
        with self.assertRaises(ValueError):
            inventory("web", pairs * 2)
        entry["capabilities"].append("export")
        with self.assertRaises(ValueError):
            inventory("web", pairs)

    def test_worker_exception_isolated_and_no_handoff(self):
        self.prepare(["android-direct", "google-play"])
        real = export.android.branch

        def interrupted(root, execution, target, *args):
            if target == "android-direct":
                raise RuntimeError("synthetic interruption")
            return real(root, execution, target, *args)

        with patch.object(export.android, "branch", interrupted):
            result = self.execute()
        self.assertEqual(result["branches"]["android-direct"]["status"], "QUARANTINED")
        self.assertEqual(result["branches"]["google-play"]["status"], "BLOCKED")
        pin = digest(self.output / "index.json")
        rows = review(self.store, self.source, self.output, pin)["review"]["branches"]
        for row in rows.values():
            self.assertIsNone(row["runtime"])
            self.assertIsNone(row["delivery"]["candidate"])
        with self.assertRaises(ValueError):
            review(self.store, self.source, self.output, "0" * 64)

    @unittest.skipUnless(fixture.BROWSER, "shared Chromium required")
    def test_parallel_graph_runtime_and_custody(self):
        self.prepare()
        barrier = Barrier(4, timeout=5)

        def sync(worker):
            def checked(*args, **kwargs):
                if args[2] != "web+pwa":
                    barrier.wait()
                return worker(*args, **kwargs)
            return checked

        with (patch.object(export.web, "branch", sync(export.web.branch)),
              patch.object(export.android, "branch", sync(export.android.branch)),
              patch.object(export.ios, "branch", sync(export.ios.branch))):
            self.execute()
        spans = json.loads((self.output / "coordination.json").read_bytes())["intervals"]
        first = [s for k, s in spans.items() if k != "web+pwa"]
        self.assertLess(max(s["start_ns"] for s in first), min(s["end_ns"] for s in first))
        self.assertGreaterEqual(spans["web+pwa"]["start_ns"], spans["web"]["end_ns"])
        pin = digest(self.output / "index.json")

        def restart():
            return review(self.store, self.source, self.output, pin, startup_ms=5000)

        result = restart()
        self.assertEqual(result, restart())
        self.assertEqual(result["sha256"], _digest(result["review"]))
        rows = result["review"]["branches"]
        for target in export.WEB:
            runtime = rows[target]["runtime"]
            for stage in ("initialization", "rendering", "interaction", "state", "diagnostics"):
                self.assertEqual(runtime[stage], "LOCAL_PASS")
            self.assertEqual(runtime["installation"], "NOT_VERIFIED")
            self.assertEqual(runtime["human_playability"], "NOT_APPLICABLE")
            delivery = rows[target]["delivery"]
            self.assertEqual(delivery["candidate"]["destination"], target)
            self.assertFalse(delivery["authorized"] or delivery["accepted"] or delivery["transferred"])
        self.assertEqual(rows["web+pwa"]["runtime"]["update_recovery"], "LOCAL_PASS")
        (self.output / rows["web"]["job"] / "site.zip").write_bytes(b"damaged")
        after = restart()["review"]["branches"]
        self.assertEqual(after["web"]["status"], "QUARANTINED")
        self.assertIsNone(after["web"]["delivery"]["candidate"])
        self.assertEqual(after["web+pwa"], rows["web+pwa"])
