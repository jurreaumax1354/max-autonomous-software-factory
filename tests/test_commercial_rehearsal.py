from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from factory.runtime.product_intake import _digest
from tools.commercial_rehearsal import fulfill, local_release, reconcile


class CommercialTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.package = Path(tmp.name) / "site.zip"
        self.package.write_bytes(b"fixture")
        self.offer = dict(digest=sha256(b"fixture").hexdigest(), version="1",
                          priceMinor=125, currency="USD")
        self.events = [dict(event="fixture-" + action, action=action, order="fixture-order",
                            amount=125, currency="USD", offer=_digest(self.offer))
                       for action in ("checkout", "paid", "delivered", "refund")]

    def test_delivery_and_refund(self):
        for count in (0, 1, 3, 4):
            with self.assertRaises(ValueError):
                fulfill(self.offer, self.events[:count], "fixture-order", self.package)
        self.assertEqual(fulfill(self.offer, self.events[:2], "fixture-order", self.package), b"fixture")
        refunded = reconcile(self.offer, self.events)
        self.assertEqual(refunded["active_downloads"], [])
        self.assertEqual(refunded["simulated_net_minor"], 0)

    def test_no_replay_or_double_count(self):
        result = reconcile(self.offer, self.events[:3] + self.events[:3])
        self.assertEqual(result["simulated_net_minor"], 125)
        with self.assertRaises(ValueError):
            reconcile(self.offer, self.events + [dict(self.events[0], order="fixture-other")])

    def test_wrong_order_price_currency_or_version(self):
        for change in (dict(order="fixture-other"), dict(amount=124), dict(currency="EUR"),
                       dict(offer=_digest(dict(self.offer, version="2")))):
            with self.assertRaises(ValueError):
                reconcile(self.offer, [self.events[0], dict(self.events[1], **change)])

    def test_cancelled_or_unpaid(self):
        with self.assertRaises(ValueError):
            reconcile(self.offer, [self.events[0], self.events[2]])
        with self.assertRaises(ValueError):
            reconcile(self.offer, [self.events[0], dict(self.events[2], action="cancel"), self.events[1]])

    def test_substitution_after_checkout(self):
        self.package.write_bytes(b"other")
        with self.assertRaisesRegex(ValueError, "delivery mismatch"):
            fulfill(self.offer, self.events[:2], "fixture-order", self.package)

    def test_checkpoint_before_parsing(self):
        with self.assertRaisesRegex(ValueError, "checkpoint mismatch"):
            local_release(b"changed", "0" * 64, b"fixture")
