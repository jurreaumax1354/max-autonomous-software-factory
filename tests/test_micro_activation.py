import hmac
import json
import os
from pathlib import Path
import tempfile
import time
import unittest

from tools.micro_orders import FixtureLedger
from tools.micro_web import build


class Activation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        work = tempfile.TemporaryDirectory()
        cls.addClassCleanup(work.cleanup)
        cls.root = Path(work.name)
        cls.releases = {}
        for product in ("pattern", "focus"):
            cls.releases[product] = build(product, cls.root / product)
            repeat = build(product, cls.root / (product + "-repeat"))
            if repeat["artifacts"] != cls.releases[product]["artifacts"]:
                raise AssertionError("non-reproducible build")

    def setUp(self):
        self.key = os.urandom(32)
        self.db = self.root / self._testMethodName
        self.ledger = self.open()
        self.package = self.root / "pattern/site.zip"
        self.order = self.ledger.checkout(self.releases["pattern"], "fixture-a", "fixture-1", self.package)
        self.session = self.order.pop("session")
        self.snapshot = dict(session=self.session, livemode=False, offer=self.order,
                             tax=25, processorFee=30, state="paid")

    def open(self):
        ledger = FixtureLedger(self.db, self.key, lambda _: self.snapshot)
        self.addCleanup(ledger.db.close)
        return ledger

    def notify(self, event="one", age=0, corrupt=False, live=False, session=None):
        body = json.dumps(dict(id="evt_fixture_"+event, livemode=live,
                               data={"object":{"id":session or self.session}})).encode()
        stamp = str(int(time.time()) - age)
        sig = hmac.digest(self.key, stamp.encode()+b"."+body, "sha256").hex()
        return self.ledger.receive(body + (b" " if corrupt else b""), f"t={stamp},v1={sig}")

    def download(self):
        return self.ledger.download("fixture-1", "fixture-a", self.package)

    def test_payment_refund_and_restart(self):
        with self.assertRaises(ValueError):
            self.download()
        self.assertEqual(self.notify()["fulfillmentState"], "entitled")
        self.assertEqual(self.download(), self.package.read_bytes())
        self.ledger.db.close()
        self.ledger = self.open()
        self.assertEqual(self.notify(), "duplicate")
        self.assertEqual(self.notify("again")["fulfillmentState"], "delivered")
        self.snapshot["state"] = "refunded"
        self.notify("refund")
        with self.assertRaises(ValueError):
            self.download()
        self.snapshot["state"] = "paid"
        with self.assertRaises(ValueError):
            self.notify("late")
        summary = self.ledger.summary()
        self.assertIsNone(summary["verifiedRevenue"])
        self.assertEqual(summary["simulatedMinor"], dict(amount=399, tax=25, processorFee=30,
                                                        marketplaceFeeIfApplicable=0, refunds=399))

    def test_signature_scope_and_readback(self):
        for bad in (dict(age=301), dict(corrupt=True), dict(live=True), dict(session="unknown")):
            with self.assertRaises(ValueError):
                self.notify(**bad)
        for change in (dict(amount=1), dict(currency="EUR"), dict(productId="MAX-FOCUS")):
            self.snapshot["offer"] = dict(self.order, **change)
            with self.assertRaises(ValueError):
                self.notify()
        self.snapshot["offer"] = self.order
        self.snapshot["state"] = "pending"
        with self.assertRaises(ValueError):
            self.notify()
        with self.assertRaises(ValueError):
            self.download()

    def test_dispute_and_isolation(self):
        self.notify()
        with self.assertRaises(ValueError):
            self.ledger.download("fixture-1", "fixture-b", self.package)
        with self.assertRaises(ValueError):
            self.ledger.download("fixture-1", "fixture-a", self.root / "focus/site.zip")
        self.snapshot["state"] = "disputed"
        self.notify("dispute")
        self.assertEqual(self.ledger.summary()["openDisputes"], 1)
        with self.assertRaises(ValueError):
            self.download()

    def test_sku_substitution(self):
        with self.assertRaises(ValueError):
            self.ledger.checkout(self.releases["focus"], "fixture-b", "fixture-2", self.package)
        focus = self.ledger.checkout(self.releases["focus"], "fixture-b", "fixture-2",
                                     self.root / "focus/site.zip")
        self.assertEqual(focus["amount"], 499)

    def test_no_reserved_job(self):
        with self.assertRaises(ValueError):
            build("portal-runner", self.root / "blocked")
