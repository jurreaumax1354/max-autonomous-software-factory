"""Offline owner evidence intake. No transport, signing, grant or activation API."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re

from factory.runtime.sim_distribution import strict_json
from tools.connection_readiness import FIELDS, FIXED, FIXTURE_REFS, PROFILE, review as review_profile, validate


ROOT = PROFILE.parents[1]
POLICY = PROFILE.with_name("owner-attestations.json")
EXCLUSIONS = ["production", "spending", "external_distribution", "activation", "grant_issuance"]
COMMON = {"identity", "authority", "decision", "revocation"}
CONTEXT = {"environment_id", "project", "job"}
RECORD = {"version", "id", "owner", "system", "role", "approver", "authority_basis",
          "repositories", "environment", "interface", "endpoint", "scope", "exclusions",
          "evidence", "issued_at", "expires_at", "revocation_method", "decision"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def shape(value, keys):
    require(type(value) is dict and value.keys() == keys, "invalid_fields")


def reference(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9:_.-]{0,127}", value)
            and value.lower() not in FIXTURE_REFS
            and not re.search(r"synthetic|fixture|dummy|mock", value, re.I), "invalid_reference")


def person(value):
    reference(value)
    require(re.fullmatch(r"person:[a-z0-9][a-z0-9._-]+", value)
            and not re.search(r"test|example", value), "invalid_identity")


def instant(value):
    require(isinstance(value, str) and value.endswith("Z") and "T" in value, "invalid_utc")
    try:
        stamp = datetime.fromisoformat(value)
    except ValueError:
        raise ValueError("invalid_utc") from None
    require(stamp.tzinfo is timezone.utc, "invalid_utc")
    return stamp


def fingerprint(record):
    return sha256(json.dumps(record, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def evidence(directory, digest):
    require(isinstance(digest, str) and re.fullmatch("[a-f0-9]{64}", digest), "invalid_digest")
    path = directory / digest
    require(not path.is_symlink() and path.is_file() and path.stat().st_size > 0, "missing_evidence")
    with path.open("rb") as stream:
        require(file_digest(stream, "sha256").hexdigest() == digest, "digest_mismatch")


def check_record(record, policy, directory, now):
    shape(record, RECORD)
    key = record["owner"]
    spec = policy["owners"][key]
    require(type(record["version"]) is int and record["version"] == 1, "invalid_version")
    for field in ("id", "endpoint", "authority_basis", "revocation_method"):
        reference(record[field])
    person(record["approver"])
    require(record["decision"] in ("APPROVE", "DENY"), "invalid_decision")
    require(all(record[k] == spec[k] for k in ("system", "role", "interface")), "wrong_owner_or_interface")
    require(record["repositories"] == policy["repositories"], "wrong_implementation")
    require(record["environment"] == "nonproduction" and record["exclusions"] == EXCLUSIONS,
            "wrong_boundary")
    scope = record["scope"]
    shape(scope, CONTEXT | {"permission", "bindings"})
    require(scope["permission"] == spec["action"], "wrong_permission")
    shape(scope["bindings"], set(FIELDS[key].split()))
    for field in CONTEXT:
        reference(scope[field])
        require(scope["bindings"].get(field, scope[field]) == scope[field], "inconsistent_scope")
    if key == "factory":
        require(scope["bindings"]["endpoint"] == record["endpoint"], "wrong_endpoint")
    for value in scope["bindings"].values():
        reference(value)
    issued, end = instant(record["issued_at"]), instant(record["expires_at"])
    require(issued <= now and issued < end, "invalid_window")
    shape(record["evidence"], COMMON | set(spec["evidence"]))
    for digest in record["evidence"].values():
        evidence(directory, digest)
    require(len(set(record["evidence"].values())) == len(record["evidence"]), "duplicate_evidence")
    return issued, end


def trusted_review(policy, directory, now):
    # The pin comes only from separately controlled repository configuration.
    pin = policy["review_sha256"]
    if pin is None:
        return None
    evidence(directory, pin)
    raw = (directory / pin).read_bytes()
    require(sha256(raw).hexdigest() == pin, "review_changed")
    review = strict_json(raw)
    shape(review, {"version", "verifier", "verified_at", "valid_until", "context", "records"})
    require(type(review["version"]) is int and review["version"] == 1, "invalid_review_version")
    person(review["verifier"])
    shape(review["context"], CONTEXT)
    require(instant(review["verified_at"]) <= now < instant(review["valid_until"]), "stale_review")
    require(type(review["records"]) is dict and review["records"].keys() <= FIELDS.keys(),
            "unknown_review_group")
    return review


def assess(record, row, review, directory, issued, end, now):
    key = record["owner"]
    if end <= now:
        row.update(state="EXPIRED", deficiency="attestation_expired")
        return
    if record["decision"] == "DENY":
        row.update(state="DENIED", deficiency="denial_received")
    if not review or key not in review["records"]:
        return
    proof = review["records"][key]
    shape(proof, {"record_sha256", "approver", "authority_basis", "authority_until",
                  "verification_evidence", "status"})
    require(proof["record_sha256"] == fingerprint(record), "review_mismatch")
    require(proof["approver"] == record["approver"] != review["verifier"], "identity_or_independence")
    require(proof["authority_basis"] == record["authority_basis"], "unverified_authority")
    require(all(record["scope"][k] == v for k, v in review["context"].items()), "wrong_trial")
    require(issued <= instant(review["verified_at"]), "premature_review")
    evidence(directory, proof["verification_evidence"])
    require(proof["verification_evidence"] not in record["evidence"].values(), "owner_evidence_only")
    if proof["status"] == "REVOKED":
        row.update(state="REVOKED", revocation="REVOKED", deficiency="withdrawn")
        return
    require(proof["status"] == "CONFIRMED" and instant(proof["authority_until"]) >= end,
            "unverified_authority")
    row.update(approver=record["approver"], verifier=review["verifier"],
               verified_at=review["verified_at"], review_until=review["valid_until"],
               revocation="CURRENT_AT_REVIEW", verification="VERIFIED")
    if record["decision"] == "APPROVE":
        row.update(state="VERIFIED", deficiency=None)


def register(records, directory, policy, now):
    validate(strict_json(PROFILE.read_bytes()))
    shape(policy, {"version", "review_sha256", "repositories", "owners"})
    require(type(policy["version"]) is int and policy["version"] == 1, "unknown_policy")
    shape(policy["owners"], set(FIELDS))
    require(type(records) is list and all(type(r) is dict and r.get("owner") in FIELDS
            and isinstance(r.get("id"), str) for r in records), "unroutable_record")
    review = trusted_review(policy, directory, now)
    if review:
        require(all(r.get("approver") != review["verifier"] for r in records), "self_review")
    ids = Counter(r["id"] for r in records)
    rows = {}
    for key, spec in policy["owners"].items():
        group = [r for r in records if r["owner"] == key]
        state = "REQUEST_PREPARED" if (ROOT / spec["packet"]).is_file() else "NOT_REQUESTED"
        if spec["dispatch_reference"]:
            reference(spec["dispatch_reference"])
            state = "AWAITING_OWNER"
        row = rows[key] = {**spec, "state": state, "received": len(group), "approver": None,
                           "verification": "UNVERIFIED", "verifier": None, "verified_at": None,
                           "expires_at": None, "revocation": "UNKNOWN", "deficiency": "no_decision"}
        if not group:
            continue
        record = group[0]
        row["state"] = "AWAITING_OWNER"
        if len(group) != 1 or ids[record["id"]] != 1:
            row.update(state="CONFLICTED", deficiency="multiple_decisions_or_duplicate_id")
            continue
        try:
            issued, end = check_record(record, policy, directory, now)
            row.update(record_id=record["id"], record_sha256=fingerprint(record),
                       received_evidence=record["evidence"], expires_at=record["expires_at"],
                       deficiency="independent_review_missing")
            if record["decision"] == "APPROVE":
                row["state"] = "OWNER_APPROVED_UNVERIFIED"
            assess(record, row, review, directory, issued, end, now)
        except (OSError, ValueError) as error:
            row.update(deficiency=str(error) if isinstance(error, ValueError) else "evidence_unavailable")
    # Reconcile the six independently approved scopes with the existing
    # disabled profile rules in memory. Never write this projection to disk.
    discrepancies = []
    if all(row["state"] == "VERIFIED" for row in rows.values()):
        projection = {**FIXED, **{r["owner"]: {**r["scope"]["bindings"], "approval": r["id"]}
                                  for r in records}}
        discrepancies = [gap for gap in review_profile(projection)["discrepancies"]
                         if gap != "missing:observation"]
        if discrepancies:
            for row in rows.values():
                row.update(state="CONFLICTED", deficiency="inconsistent_joint_scope")
    return {"version": 1, "assessed_at": now.isoformat(), "review_sha256": policy["review_sha256"],
            "joint_discrepancies": discrepancies,
            "owners": rows, "activation": "DISABLED", "operational_connection": "BLOCKED",
            "operational_authorization": "NOT_VERIFIED",
            "all_owners_verified": all(row["state"] == "VERIFIED" for row in rows.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intake", type=Path, nargs="?", help="directory with records.json and digest files")
    args = parser.parse_args()
    try:
        records = strict_json((args.intake / "records.json").read_bytes()) if args.intake else []
        report = register(records, args.intake or Path.cwd(), strict_json(POLICY.read_bytes()),
                          datetime.now(timezone.utc))
    except (OSError, TypeError, ValueError, RecursionError):
        parser.error("BLOCKED: invalid intake, policy or independent review")
    print(json.dumps(report, indent=2))
    return 0 if report["all_owners_verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
