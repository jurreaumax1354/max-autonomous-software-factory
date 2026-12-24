"""Local fixtures only. No HTTP listener, live checkout, customer data or distribution."""
import hashlib
import hmac
import json
import re
import sqlite3
import time

from factory.runtime.product_intake import _digest
from factory.runtime.sim_distribution import strict_json
from factory.runtime.web_package import pack, verify_package
from tools.micro_web import CATALOG, PINS


def notice(body, signature, key, now):
    """Portal sandbox-webhook.ts convention: authenticate exact bytes before parsing."""
    if len(body) > 262144 or len(signature) > 2048 or len(key) < 32:
        raise ValueError("invalid notice")
    parts = [part.strip() for part in signature.split(",")]
    timestamps = [part[2:] for part in parts if part.startswith("t=")]
    if len(timestamps) != 1 or not re.fullmatch("[0-9]{10}", timestamps[0]):
        raise ValueError("invalid timestamp")
    stamp = timestamps[0]
    expected = hmac.digest(key, stamp.encode() + b"." + body, "sha256").hex()
    if abs(now - int(stamp)) > 300 or not any(
            re.fullmatch("v1=[a-f0-9]{64}", part) and hmac.compare_digest(part[3:], expected)
            for part in parts):
        raise ValueError("invalid signature or stale notice")
    event = strict_json(body)
    if event["livemode"] is not False or not re.fullmatch("evt_fixture_[a-z0-9]+", event["id"]):
        raise ValueError("only synthetic events")
    return event["id"], event["data"]["object"]["id"]


class FixtureLedger:
    """Single local test merchant. Read back a normalized full snapshot, never event amounts."""

    def __init__(self, path, key, readback):
        self.key = key
        self.readback = readback
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS orders(
                id TEXT PRIMARY KEY, session TEXT UNIQUE NOT NULL, offer TEXT NOT NULL,
                created INTEGER NOT NULL, state TEXT, receipt TEXT);
            CREATE TABLE IF NOT EXISTS events(
                id TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, receipt TEXT NOT NULL);
        """)

    def checkout(self, release, customer, order, package):
        if not all(re.fullmatch("fixture-[a-z0-9]+", v) for v in (customer, order)):
            raise ValueError("fixture references only")
        item, = [x for x in CATALOG["items"] if x["sku"] == release["projectId"] and "source" in x]
        if release["targets"] != {"web": "LOCAL_ONLY"} or release["publicationStatus"] != "NOT_SUBMITTED":
            raise ValueError("local Web samples only")
        verified = verify_package(package, PINS[item["source"]])
        source = [dict(path=name, bytes=len(verified[name]), sha256=pin)
                  for name, pin in sorted(PINS[item["source"]].items())]
        if (release["sourceRevision"] != "sha256:" + _digest(source)
                or release["productVersion"] != "0.1.0"
                or release["artifacts"][0]["sha256"] != hashlib.sha256(pack(verified)).hexdigest()):
            raise ValueError("unmatched release")
        offer = dict(orderId=order, productId=item["sku"], productVersion=release["productVersion"],
                     customerRef=customer, paymentProvider="stripe-format-fixture",
                     amount=item["priceMinor"], currency=CATALOG["currency"],
                     provenance=release["artifacts"][0]["sha256"])
        session = "cs_test_fixture_" + _digest(offer)
        with self.db:
            self.db.execute("INSERT INTO orders VALUES(?,?,?,?,NULL,NULL)",
                            (order, session, json.dumps(offer), int(time.time())))
        return dict(session=session, **offer)

    def receive(self, body, signature):
        event, session = notice(body, signature, self.key, int(time.time()))
        fingerprint = hashlib.sha256(body).hexdigest()
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            prior = self.db.execute("SELECT fingerprint FROM events WHERE id=?", (event,)).fetchone()
            if prior:
                if prior[0] != fingerprint:
                    raise ValueError("conflicting replay")
                return "duplicate"
            row = self.db.execute("SELECT offer,created,state,receipt FROM orders WHERE session=?", (session,)).fetchone()
            if not row:
                raise ValueError("unknown session")
            offer, created, previous, last = row
            offer = json.loads(offer)
            current = self.readback(session)
            if (current["livemode"] is not False or current["session"] != session
                    or _digest(current["offer"]) != _digest(offer)):
                raise ValueError("provider mismatch")
            state = current["state"]
            allowed = {
                None: {"paid", "disputed", "refunded"},
                "paid": {"paid", "disputed", "refunded"},
                "disputed": {"disputed", "refunded"},
                "refunded": {"refunded"},
            }
            if state not in allowed[previous]:
                raise ValueError("invalid payment state")
            tax, fee = current["tax"], current["processorFee"]
            if any(type(n) is not int or not 0 <= n <= offer["amount"] for n in (tax, fee)):
                raise ValueError("invalid fee or tax")
            receipt = dict(**offer, createdAt=created, settledAt=None, providerEventId=event,
                           tax=tax, processorFee=fee, marketplaceFeeIfApplicable=0,
                           refunds=offer["amount"] if state == "refunded" else 0,
                           disputeState="open" if state == "disputed" else "none",
                           fulfillmentState="entitled" if state == "paid" else "revoked")
            if state == previous == "paid":
                receipt["fulfillmentState"] = json.loads(last)["fulfillmentState"]
            raw = json.dumps(receipt)
            self.db.execute("INSERT INTO events VALUES(?,?,?)", (event, fingerprint, raw))
            self.db.execute("UPDATE orders SET state=?, receipt=? WHERE session=?", (state, raw, session))
            return receipt

    def download(self, order, customer, package):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self.db.execute("SELECT receipt FROM orders WHERE id=? AND state='paid'", (order,)).fetchone()
            if not row or json.loads(row[0])["customerRef"] != customer:
                raise ValueError("no entitlement")
            receipt = json.loads(row[0])
            data = package.read_bytes()
            if hashlib.sha256(data).hexdigest() != receipt["provenance"]:
                raise ValueError("package mismatch")
            receipt["fulfillmentState"] = "delivered"
            self.db.execute("UPDATE orders SET receipt=? WHERE id=?", (json.dumps(receipt), order))
            return data

    def summary(self):
        receipts = [json.loads(r) for r, in self.db.execute("SELECT receipt FROM orders WHERE receipt IS NOT NULL")]
        totals = {k: sum(row[k] for row in receipts) for k in
                  ("amount", "tax", "processorFee", "marketplaceFeeIfApplicable", "refunds")}
        return dict(simulatedMinor=totals, currency=CATALOG["currency"], verifiedRevenue=None,
                    openDisputes=sum(row["disputeState"] == "open" for row in receipts))
