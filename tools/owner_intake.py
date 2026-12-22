"""Offline custody and reconciliation for owner-attestation v1 (POSIX)."""

import argparse
import base64
from datetime import datetime, timezone
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
from tempfile import NamedTemporaryFile

from tools import owner_attestations as v1
from tools.owner_attestations import fingerprint, instant, require, shape, strict_json


TRUST = v1.POLICY.with_name("owner-intake.json")
LIMIT = 8 * 1024 * 1024
CHECKS = {"identity", "authority", "delegation", "implementation", "scope",
          "environment", "revocation", "independence"}


def read(path, limit=LIMIT):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        require(stat.S_ISREG(os.fstat(fd).st_mode), "not_regular")
        data = stream.read(limit + 1 if limit >= 0 else -1)
        require(limit < 0 or len(data) <= limit, "oversize")
        return data


def publish(path, data, *, replace=False):
    # Stage on the same filesystem. No partially written file is ever current.
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
        tmp.write(data)
        tmp.flush()
        os.fchmod(tmp.fileno(), 0o400)
        os.fsync(tmp.fileno())
    try:
        if replace:
            os.replace(temp, path)
        else:
            os.link(temp, path)
        fd = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        temp.unlink(missing_ok=True)


def digest_id(value):
    require(isinstance(value, str) and re.fullmatch("[a-f0-9]{64}", value), "invalid_digest")


def blob(store, digest):
    digest_id(digest)
    data = read(store / digest)
    require(data and sha256(data).hexdigest() == digest, "changed_evidence")
    return data


def save(store, data):
    digest = sha256(data).hexdigest()
    if not (store / digest).exists():
        publish(store / digest, data)
    require(blob(store, digest) == data, "custody_mismatch")
    return digest


def context():
    policy = strict_json(read(v1.POLICY))
    trust = strict_json(read(TRUST))
    shape(trust, {"version", "receipts", "reviewer_appointment"})
    require(type(trust["version"]) is int and trust["version"] == 1
            and type(trust["receipts"]) is dict, "invalid_trust_policy")
    packets = {key: sha256(read(v1.ROOT / spec["packet"])).hexdigest()
               for key, spec in policy["owners"].items()}
    return {"policy": policy, "trust": trust, "packets": packets}


def import_pins(store, source, ctx):
    """Import only custody-controlled pins; never discover trust in an envelope."""
    def fetch(pin):
        digest_id(pin)
        if not (store / pin).exists():
            require(source is not None, "missing_custodian_export")
            save(store, blob(source, pin))
        return strict_json(blob(store, pin))

    policy, trust = ctx["policy"], ctx["trust"]
    for spec in policy["owners"].values():
        if spec["dispatch_reference"]:
            fetch(spec["dispatch_reference"])
    for pin in trust["receipts"].values():
        fetch(pin)
    if trust["reviewer_appointment"]:
        fetch(trust["reviewer_appointment"])
    if policy["review_sha256"]:
        snapshot = fetch(policy["review_sha256"])
        for item in snapshot["records"].values():
            fetch(item["verification_evidence"])


def receive(store, ctx, raw_id, at, accepted, *, replay):
    """The exact original envelope remains in custody, even on rejection."""
    raw = blob(store, raw_id)
    outcome = {"envelope": raw_id, "received_at": at, "intake": "REJECTED"}
    try:
        msg = strict_json(raw)
        shape(msg, {"version", "packet", "packet_sha256", "submission_id", "submitted_at",
                    "submitter", "provenance", "record", "artifacts"})
        key = msg["packet"]
        require(type(msg["version"]) is int and msg["version"] == 1, "unsupported_version")
        require(key in ctx["packets"], "unknown_packet")
        outcome["packet"] = key
        require(msg["packet_sha256"] == ctx["packets"][key], "wrong_packet")
        record = msg["record"]
        shape(record, v1.RECORD)
        require(record["owner"] == key, "wrong_owner")
        v1.reference(msg["submission_id"])
        v1.reference(msg["provenance"])
        v1.person(msg["submitter"])
        require(msg["submitter"] == record["approver"], "not_accountable_submitter")
        shape(record["evidence"], v1.COMMON | set(ctx["policy"]["owners"][key]["evidence"]))
        require(not any(old["submission_id"] == msg["submission_id"]
                        or old["decision_sha256"] == record["evidence"]["decision"]
                        or old["record_sha256"] == fingerprint(record)
                        or old["envelope"] == raw_id for old in accepted), "duplicate_submission")
        pin = ctx["trust"]["receipts"].get(raw_id)
        require(pin, "no_authenticated_receipt")
        receipt = strict_json(blob(store, pin))
        shape(receipt, {"envelope", "submitter", "provenance", "authenticated_at", "authenticator"})
        v1.person(receipt["authenticator"])
        require(receipt["envelope"] == raw_id and receipt["submitter"] == msg["submitter"]
                and receipt["provenance"] == msg["provenance"]
                and receipt["authenticator"] != msg["submitter"], "unauthenticated")
        require(instant(record["issued_at"]) <= instant(msg["submitted_at"])
                <= instant(receipt["authenticated_at"]) <= instant(at), "invalid_chronology")
        shape(msg["artifacts"], set(record["evidence"].values()))
        for digest, item in msg["artifacts"].items():
            digest_id(digest)
            shape(item, {"type", "base64"})
            data = base64.b64decode(item["base64"], validate=True)
            require(data and sha256(data).hexdigest() == digest, "artifact_mismatch")
            require(item["type"] in ("text/plain", "application/json"), "unsupported_type")
            text = data.decode("utf-8")
            require(text.strip() and "\x00" not in text, "invalid_text")
            if item["type"] == "application/json":
                strict_json(data)
            if replay:
                require(blob(store, digest) == data, "artifact_changed")
            else:
                save(store, data)
        _, end = v1.check_record(record, ctx["policy"], store, instant(at))
        require(instant(at) < end, "expired_on_arrival")
        outcome.update(intake="ACCEPTED", submission_id=msg["submission_id"],
                       submitted_at=msg["submitted_at"], receipt=pin,
                       decision_sha256=record["evidence"]["decision"],
                       record_sha256=fingerprint(record))
    except (TypeError, ValueError, KeyError, RecursionError) as exc:
        reason = str(exc) if isinstance(exc, ValueError) else ""
        outcome["reason"] = reason if re.fullmatch("[a-z_]+", reason) else "malformed"
    return outcome


def review_gate(store, ctx, records, accepted, now):
    """Additional intake checks on the independently pinned v1 verification evidence."""
    policy = ctx["policy"]
    if policy["review_sha256"]:
        blob(store, policy["review_sha256"])
    review = v1.trusted_review(policy, store, now)
    if not review:
        return
    reviewer = review["verifier"]
    checked = instant(review["verified_at"])
    appointment = strict_json(blob(store, ctx["trust"]["reviewer_appointment"]))
    shape(appointment, {"reviewer", "appointing_authority", "role", "start", "end", "revoked"})
    v1.person(appointment["appointing_authority"])
    require(appointment["reviewer"] == reviewer != appointment["appointing_authority"]
            and appointment["role"] == "independent-owner-review" and appointment["revoked"] is False
            and instant(appointment["start"]) <= checked <= now < instant(appointment["end"]),
            "reviewer_not_authorized")
    require(all(reviewer != r["approver"] for r in records), "self_review")
    for submission in accepted:
        receipt = strict_json(blob(store, submission["receipt"]))
        require(reviewer != receipt["authenticator"], "reviewer_is_authenticator")
    for key, proof in review["records"].items():
        matches = [e for e in accepted if e["packet"] == key and e["record_sha256"] == proof["record_sha256"]]
        require(len(matches) == 1, "unmatched_review")
        entry = matches[0]
        require(instant(entry["received_at"]) <= checked, "premature_review")
        findings = strict_json(blob(store, proof["verification_evidence"]))
        shape(findings, {"envelope", "receipt", "appointment", "checks"})
        require(findings["envelope"] == entry["envelope"] and findings["receipt"] == entry["receipt"]
                and findings["appointment"] == ctx["trust"]["reviewer_appointment"], "wrong_review_subject")
        shape(findings["checks"], CHECKS)
        for name, value in findings["checks"].items():
            expected = "REVOKED" if name == "revocation" and proof["status"] == "REVOKED" else "PASS"
            require(value == expected, "unsupported_review_finding")
    return review


def project(store, ctx, submissions, at):
    now = instant(at)
    policy = ctx["policy"]
    accepted = [e for e in submissions if e["intake"] == "ACCEPTED"]
    records = [strict_json(blob(store, e["envelope"]))["record"] for e in accepted]
    for record in records:
        for digest in record["evidence"].values():
            blob(store, digest)
    problem = review = None
    try:
        for entry in accepted:
            require(ctx["trust"]["receipts"].get(entry["envelope"]) == entry["receipt"],
                    "receipt_withdrawn")
            blob(store, entry["receipt"])
        review = review_gate(store, ctx, records, accepted, now)
    except (TypeError, KeyError, ValueError) as error:
        # Preserve denials/conflicts/expiry, but never retain an earlier verification.
        problem = str(error) if re.fullmatch("[a-z_]+", str(error)) else "invalid_review"
        policy = {**policy, "review_sha256": None}
    report = v1.register(records, store, policy, now)
    report["review_problem"] = problem
    report["submissions"] = submissions.copy()
    for key, row in report["owners"].items():
        dispatch = row["dispatch_reference"]
        row["dispatched_at"] = None
        if dispatch:
            delivery = strict_json(blob(store, dispatch))
            shape(delivery, {"packet", "packet_sha256", "dispatched_at", "delivery_reference"})
            v1.reference(delivery["delivery_reference"])
            require(delivery["packet"] == key and delivery["packet_sha256"] == ctx["packets"][key]
                    and instant(delivery["dispatched_at"]) <= now, "invalid_dispatch")
            row["dispatched_at"] = delivery["dispatched_at"]
        attempts = [e for e in submissions if e.get("packet") == key]
        verified = row["verification"] == "VERIFIED"
        proof = review["records"].get(key) if review else None
        row["review_evidence"] = proof["verification_evidence"] if proof else None
        row["review_completed"] = verified or row["state"] == "REVOKED"
        if row["state"] == "REVOKED":
            row.update(verifier=review["verifier"], verified_at=review["verified_at"])
        row.update(packet_sha256=ctx["packets"][key], received=len(attempts),
                   accepted=sum(e["intake"] == "ACCEPTED" for e in attempts),
                   intake=attempts[-1]["intake"] if attempts else "NONE",
                   decision_authenticated=verified, technical_evidence_verified=verified,
                   currently_valid=row["state"] == "VERIFIED")
    return report


def transition(store, ctx, previous, submissions, at, raw_id, *, replay):
    outcome = None
    if raw_id:
        accepted = [s for s in submissions if s["intake"] == "ACCEPTED"]
        outcome = receive(store, ctx, raw_id, at, accepted, replay=replay)
        submissions.append(outcome)
    report = project(store, ctx, submissions, at)
    event = {"at": at, "previous": previous, "context": ctx, "outcome": outcome,
             "states": {k: v["state"] for k, v in report["owners"].items()},
             "review_problem": report["review_problem"],
             "reviews": {k: {field: row[field] for field in (
                 "verifier", "verified_at", "review_evidence", "verification", "revocation")}
                         for k, row in report["owners"].items() if row["review_completed"]},
             "register_sha256": fingerprint(report)}
    return event, report


def reconcile(store, ledger):
    shape(ledger, {"events", "register", "head"})
    prior, submissions = None, []
    require(type(ledger["events"]) is list and ledger["events"], "empty_history")
    last = None
    for event in ledger["events"]:
        if last:
            require(instant(event["at"]) >= instant(last), "clock_regression")
        last = event["at"]
        raw_id = event["outcome"]["envelope"] if event["outcome"] else None
        expected, report = transition(store, event["context"], prior, submissions,
                                      last, raw_id, replay=True)
        require(fingerprint(event) == fingerprint(expected), "audit_mismatch")
        prior = fingerprint(expected)
    require(prior == ledger["head"] and fingerprint(report) == fingerprint(ledger["register"]),
            "register_mismatch")
    return submissions


def run(store, command, *, envelope=None, source=None, checkpoint=None):
    require(not store.is_symlink() and store.is_dir() and not (store.stat().st_mode & 0o077),
            "private_store_required")
    path = store / "ledger.json"
    lock_fd = os.open(store / ".lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(lock_fd, "r+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        ctx = context()
        at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        require(command in {"init", "receive", "sync", "reconcile"}, "unknown_command")
        if command == "init":
            require(not path.exists(), "existing_store")
            events, submissions, prior = [], [], None
        else:
            ledger = strict_json(read(path, limit=-1))
            submissions = reconcile(store, ledger)
            events, prior = ledger["events"], ledger["head"]
            require(instant(at) >= instant(events[-1]["at"]), "clock_regression")
        if checkpoint is not None:
            require(prior == checkpoint, "checkpoint_mismatch")
        if command == "reconcile":
            require(ctx == events[-1]["context"], "policy_changed_sync_required")
            current = project(store, ctx, submissions, at)
            current["assessed_at"] = ledger["register"]["assessed_at"]
            require(fingerprint(current) == fingerprint(ledger["register"]), "stale_register_sync_required")
            return ledger
        import_pins(store, source, ctx)
        raw_id = save(store, read(envelope)) if command == "receive" else None
        event, report = transition(store, ctx, prior, submissions, at, raw_id, replay=False)
        result = {"events": events + [event], "head": fingerprint(event), "register": report}
        publish(path, json.dumps(result, indent=2, allow_nan=False).encode(), replace=True)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("init", "receive", "sync", "reconcile"))
    parser.add_argument("store", type=Path)
    parser.add_argument("--envelope", type=Path)
    parser.add_argument("--custodian", type=Path)
    parser.add_argument("--checkpoint")
    args = parser.parse_args()
    if (args.command == "receive") != bool(args.envelope):
        parser.error("receive requires --envelope; other commands forbid it")
    try:
        ledger = run(args.store, args.command, envelope=args.envelope, source=args.custodian,
                     checkpoint=args.checkpoint)
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        message = str(error) if re.fullmatch("[a-z_]+", str(error)) else "invalid_or_unavailable_input"
        parser.error(f"BLOCKED: {message}")
    print(json.dumps({"head": ledger["head"], **ledger["register"]}, indent=2))
    outcome = ledger["events"][-1]["outcome"]
    return int(bool(ledger["register"]["review_problem"]) or
               (args.command == "receive" and outcome["intake"] == "REJECTED"))


if __name__ == "__main__":
    raise SystemExit(main())
