"""Offline Web order rehearsal. Never accepts provider callbacks or grants access."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

from factory.quality.universal import review
from factory.runtime.product_intake import _digest
from factory.runtime.qualification import SCHEMA
from factory.runtime.sim_distribution import strict_json
from tools.connection_readiness import PROFILE, review as connections


def local_release(evidence, checkpoint, package):
    """Require the operator's independently retained U06 checkpoint."""
    if sha256(evidence).hexdigest() != checkpoint:
        raise ValueError("qualification checkpoint mismatch")
    record = strict_json(evidence)
    if (record["schema"] != SCHEMA or record["target"] != "web"
            or record["acceptance_state"] != "COMPLETE" or record["disposition"] != "LOCAL_ONLY"
            or record["synthetic"] is not True or record["operational"] is not False
            or record["distribution"] != "BLOCKED"
            or record["quality_gates"]["package_integrity"] != "LOCAL_PASS"
            or record["artifact_sha256"] != sha256(package).hexdigest()):
        raise ValueError("expected matching local-only Web evidence")
    assessment = review(record, budgets={})
    binding = dict(assessment["scope"], product=record["product"],
                   source_sha256=record["source_sha256"], qualification_sha256=checkpoint)
    return binding, assessment["quality_gates"]


def reconcile(offer, events):
    """Replay an ordered synthetic journal for one immutable offer, in minor units."""
    price = offer["priceMinor"]
    if (type(price) is not int or not 0 < price < 2**53
            or not re.fullmatch("[A-Z]{3}", offer["currency"])):
        raise ValueError("invalid fixture price")
    orders = {}
    seen = {}
    transitions = {
        (None, "checkout"): "pending",
        ("pending", "cancel"): "cancelled",
        ("pending", "paid"): "paid",
        ("paid", "delivered"): "delivered",
        ("paid", "refund"): "refunded",
        ("delivered", "refund"): "refunded",
    }
    pin = _digest(offer)
    for event in events:
        if (set(event) != {"event", "order", "action", "offer", "amount", "currency"}
                or event["offer"] != pin or event["currency"] != offer["currency"]
                or type(event["amount"]) is not int or event["amount"] != price):
            raise ValueError("unmatched offer")
        key, order = event["event"], event["order"]
        if not all(isinstance(v, str) and re.fullmatch(r"fixture-[a-z0-9-]+", v)
                   for v in (key, order)):
            raise ValueError("expected fixture references")
        if key in seen:
            if seen[key] != event:
                raise ValueError("conflicting event replay")
            continue
        state = transitions.get((orders.get(order), event["action"]))
        if not state:
            raise ValueError("invalid order transition")
        seen[key] = event
        orders[order] = state
    return {
        "orders": orders,
        "delivery_due": sorted(k for k, v in orders.items() if v == "paid"),
        "active_downloads": sorted(k for k, v in orders.items() if v == "delivered"),
        "simulated_net_minor": price * sum(v in ("paid", "delivered") for v in orders.values()),
        "currency": offer["currency"],
    }


def fulfill(offer, events, order, package):
    """Reopen the local artifact only for a paid, unfulfilled fixture order."""
    if order not in reconcile(offer, events)["delivery_due"]:
        raise ValueError("no matching payment")
    data = package.read_bytes()
    if sha256(data).hexdigest() != offer["digest"]:
        raise ValueError("delivery mismatch")
    return data


def rehearse(evidence, checkpoint, package):
    binding, checks = local_release(evidence, checkpoint, package.read_bytes())
    offer = {"operationId": "fixture-web", "version": binding["product"]["product_version"],
             "digest": binding["artifact_sha256"], "priceMinor": 100, "currency": "USD",
             "release": binding}
    events = []

    def observe(action):
        events.append(dict(event="fixture-" + action, order="fixture-order", action=action,
                           offer=_digest(offer), amount=offer["priceMinor"], currency=offer["currency"]))
        return reconcile(offer, events)

    pending = observe("checkout")
    paid = observe("paid")
    delivered = fulfill(offer, events, "fixture-order", package)
    fulfilled = observe("delivered")
    refunded = observe("refund")
    return {
        "contract": "factory-commercial-rehearsal/v1", "environment": "synthetic-local",
        "offer": offer, "events": events, "snapshots": [pending, paid, fulfilled, refunded],
        "local_bytes_read": len(delivered), "quality": checks, "connections": connections(strict_json(PROFILE.read_bytes())),
        "published": False, "external_distribution": False, "execution_authorized": False,
        "verified_revenue": None, "commercial_readiness": "BLOCKED",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("qualification", type=Path)
    parser.add_argument("checkpoint")
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    print(json.dumps(rehearse(args.qualification.read_bytes(), args.checkpoint,
                              args.package), indent=2, sort_keys=True))
