"""Read-only U06/U07 branch reconciliation; no credentials or destination dispatch."""
import argparse
from datetime import datetime
import json
from pathlib import Path

from factory.quality.programme import runtime_stages
from factory.quality.provenance import compare
from factory.quality.universal import review
from factory.runtime import first_party_pwa
from factory.runtime.acceptance import _hash
from factory.runtime.product_intake import _digest
from factory.runtime.sim_distribution import strict_json
from tools import consolidated_export, programme, proof_world_pwa


def pinned(path, checkpoint):
    if path.is_symlink():
        raise ValueError("unsafe evidence path")
    raw = path.read_bytes()
    if _hash(raw) != checkpoint:
        raise ValueError("evidence digest mismatch: " + path.name)
    return strict_json(raw)


def candidate(index, target, qualification, receipt):
    """Project a reconciled branch into a non-authorizing, digest-bound review request."""
    row = index["branches"][target]
    result = receipt["result"]
    product = qualification["product"]
    if (receipt["synthetic"] is not True or result["authorization_mode"] != "synthetic-local"
            or receipt["authorization"]["provider_id"] != "synthetic-factory-provider"
            or row["local_pass"] is not True or row["target"] != target
            or row["delivery_accepted"] is not False or row["acceptance_state"] != "COMPLETE"
            or _digest(qualification) != row["qualification_sha256"]
            or _digest(receipt) != row["evidence_sha256"]["acceptance.json"]
            or _digest(result) != receipt["result_sha256"]
            or receipt["manifest_sha256"] != row["manifest_sha256"]
            or receipt["authorization"]["allowed"] is not True
            or not any(d["decision_id"] == receipt["authorization"]["decision_id"]
                       and d["provider_id"] == receipt["authorization"]["provider_id"]
                       and d["action"] == "package" and d["allowed"] is True for d in row["authorization"])
            or receipt["transaction"] != row["transaction"]
            or qualification["transaction"] != row["transaction"]
            or qualification["target"] != target or qualification["job"] != row["job"]
            or qualification["plan_sha256"] != index["execution_sha256"]
            or product["product_id"] != index["product"] or product["product_version"] != index["version"]
            or qualification["artifact_sha256"] != row["artifact_sha256"]
            or qualification["source_sha256"] != index["source_sha256"]):
        raise ValueError("unmatched acceptance scope")
    accepted, expiry = (datetime.fromisoformat(receipt[k]) for k in ("accepted_at", "expires_at"))
    if accepted.tzinfo is None or expiry.tzinfo is None or accepted >= expiry:
        raise ValueError("invalid acceptance time")
    expected = dict(job=row["job"], product=index["product"], version=index["version"],
                    target=target, plan=index["execution_sha256"], source=index["source_sha256"],
                    production_plan=index["production_plan_sha256"], intake=index["intake_id"],
                    artifact_sha256=row["artifact_sha256"], recipe_sha256=_digest(row["recipe"]),
                    adapter_sha256=_digest(row["adapter"]))
    if any(result.get(k) != v for k, v in expected.items()):
        raise ValueError("receipt result mismatch")
    binding = dict(expected, transaction=row["transaction"], recipe=row["recipe"]["id"],
                   qualification_sha256=row["qualification_sha256"],
                   acceptance_sha256=row["evidence_sha256"]["acceptance.json"],
                   manifest_sha256=row["manifest_sha256"], audit_sha256=row["evidence_sha256"]["audit.jsonl"],
                   decision=receipt["authorization"]["decision_id"], provider=receipt["authorization"]["provider_id"],
                   eligibility_sha256=index["eligibility_sha256"])
    return {"contract": "factory-bridge-review/v1", "binding": binding,
            "binding_sha256": _digest(binding), "handoff": programme._handoff(index, row),
            "grant_reusable": False, "synthetic_authorization": receipt["synthetic"],
            "qualification": review(qualification, budgets={}), "runtime": runtime_stages(qualification)}


def inspect(custody, checkpoint):
    """Resolve both roots independently: a derivative execution never owns its parent's build ID."""
    web = consolidated_export.reconcile(custody / "accepted-store", custody / "input/source",
                                        custody / "jobs", first_party_pwa.INDEX)
    rows, records = {}, {}
    for target, folder in (("web", "jobs"), (first_party_pwa.TARGET, "pwa")):
        try:
            index = web if target == "web" else proof_world_pwa.reconcile(
                custody, custody / folder, checkpoint)
            row = index["branches"][target]
            if not row["local_pass"]:
                raise ValueError("unqualified branch")
            root = custody / folder / row["job"]
            evidence = pinned(root / "qualification.json", row["qualification_sha256"])
            receipt = pinned(root / "acceptance.json", row["evidence_sha256"]["acceptance.json"])
            rows[target] = candidate(index, target, evidence, receipt)
            records[target] = evidence
        except consolidated_export.ERRORS as exc:
            rows[target] = {"status": "QUARANTINED", "failure": type(exc).__name__}
    return rows, records


def assess(first, second):
    a, left = inspect(*first)
    b, right = inspect(*second)
    return {"contract": "factory-custody-comparison/v1", "external_distribution": False,
            "web_index": first_party_pwa.INDEX, "pwa_indexes": [first[1], second[1]],
            "runs": [a, b], "comparison": {
                target: compare(left[target], right[target]) if target in left and target in right
                else "INSUFFICIENT_EVIDENCE" for target in a}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run", nargs=2, action="append", required=True, metavar=("CUSTODY", "PWA_PIN"))
    args = cli.parse_args()
    if len(args.run) != 2:
        cli.error("supply two --run pairs")
    result = assess(*[(Path(path), pin) for path, pin in args.run])
    print(json.dumps(result, indent=2, sort_keys=True))
    if result["comparison"] != {"web": "SAME_ATTEMPT", first_party_pwa.TARGET: "OBSERVED_EQUAL"}:
        raise SystemExit(1)
