"""Reconcile a pinned synthetic export for runtime and delivery review. No dispatch."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from factory.quality.programme import runtime_stages
from factory.runtime.distribution import DistributionScope, evaluate_distribution
from factory.runtime.native_capability import inventory
from factory.runtime import ios_profile
from factory.runtime.product_intake import _digest
from factory.runtime.acceptance import _hash
from factory.runtime.sim_distribution import strict_json
from tools.consolidated_export import reconcile


def _handoff(index, row):
    scope = None
    reason = "no_accepted_package"
    if row["local_pass"]:
        target = row["target"]
        version = ios_profile.PROFILE if target == ios_profile.TARGET else row["adapter"]["version"]
        scope = DistributionScope(row["job"], index["product"], index["version"],
                                  index["execution_sha256"], target, version,
                                  target, row["artifact_sha256"])
        reason = evaluate_distribution(scope).reason
    return {"candidate": asdict(scope) if scope else None,
            "manifest_sha256": row["manifest_sha256"] if scope else None,
            "reason": reason, "requires": ["destination qualification", "AUTH-4",
                                           "approved MAX-BRIDGE transport", "verified destination receipt"],
            "authorized": False, "transferred": False, "accepted": False}


def review(store, source, root, pin, *, startup_ms=None, descriptors=()):
    index = reconcile(store, source, root, pin)
    branches = {}
    descriptors = tuple(descriptors)
    for target, row in index["branches"].items():
        runtime = None
        if not row.get("fault"):
            data = (root / row["evidence"]).read_bytes()
            if _hash(data) != row["qualification_sha256"]:
                raise ValueError("qualification changed during review")
            record = strict_json(data)
            if (record["schema"] != "manufacturing-evidence/v1" or record["job"] != row["job"]
                    or record["target"] != target or record["plan_sha256"] != index["execution_sha256"]):
                raise ValueError("unbound qualification")
            if row["local_pass"]:
                runtime = runtime_stages(record, startup_ms=startup_ms)
        branches[target] = {"job": row["job"], "status": row["status"],
                            "qualification_sha256": row["qualification_sha256"],
                            "runtime": runtime, "delivery": _handoff(index, row),
                            "native_discovery": inventory(target, descriptors)}
    body = {"contract": "factory-review/v1", "synthetic": True, "index_sha256": pin,
            "manufacturing": index["verdict"], "branches": branches, "delivery": "BLOCKED"}
    return {"review": body, "sha256": _digest(body)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("store", "source", "root"):
        parser.add_argument(name, type=Path)
    parser.add_argument("pin")
    parser.add_argument("--startup-ms", type=int)
    print(json.dumps(review(**vars(parser.parse_args())), sort_keys=True, indent=2))
