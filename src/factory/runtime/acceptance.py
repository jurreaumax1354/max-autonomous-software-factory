"""Local synthetic acceptance v1. No distributed freshness or activation API."""

from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import RLock
from uuid import uuid4


class LocalFence:
    """Only for in-process fixtures whose mutations share this lock."""

    def __init__(self):
        self.lock = RLock()
        self.generation = 0


def _hash(data):
    return sha256(data).hexdigest()


def _encode(document):
    return json.dumps(document, sort_keys=True, allow_nan=False).encode()


def _publish(path, data, validate):
    # A single winner across processes; never truncate or replace an existing record.
    with NamedTemporaryFile(dir=path.parent, prefix=".pending-") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
        validate()
        os.link(stream.name, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)


def _verify_files(root, payload, job):
    manifest = json.loads(payload)
    if manifest["job"] != job or not manifest["sha256"]:
        raise ValueError("wrong job or empty delivery")
    for name, expected in manifest["sha256"].items():
        path = root / name
        if not path.resolve().is_relative_to(root) or _hash(path.read_bytes()) != expected:
            raise ValueError("changed delivery file")
    return manifest


def accept(root, payload, result, fence, generation, refresh, record):
    """Commit an acceptance first. A manifest is only a projection of that commit."""
    if type(fence) is not LocalFence:
        raise ValueError("no local freshness primitive")
    transaction = uuid4().hex
    _verify_files(root, payload, root.name)
    authorization, expiry, recheck = refresh()
    with fence.lock:
        def validate():
            recheck()
            if fence.generation != generation or (expiry and datetime.now(timezone.utc) >= expiry):
                raise ValueError("authorization changed or expired")

        _verify_files(root, payload, root.name)
        evidence = (root / "audit.jsonl").read_bytes()
        decision = json.loads(evidence.splitlines()[-1])
        if (decision["event"] != "authorization" or decision["allowed"] is not True
                or decision["job"] != root.name or decision["action"] != "package"
                or decision["resource"] != str(root) or decision["principal"] != "local-icv:package"
                or any(decision.get(k) != v for k, v in authorization.items() if k != "bridge")):
            raise ValueError("unmatched authorization audit")
        manifest = json.loads(payload)
        if (any(manifest[k] != result[k] for k in ("job", "project", "version", "scaffold", "target"))
                or manifest["sha256"][result["artifact"]] != result["artifact_sha256"]):
            raise ValueError("unmatched result")
        entry = {
            "version": 1, "synthetic": True, "job": root.name, "transaction": transaction,
            "accepted_at": datetime.now(timezone.utc).isoformat(),
            "local_generation": generation, "authorization": authorization,
            "expires_at": expiry.isoformat() if expiry else None,
            "result": result, "result_sha256": _hash(_encode(result)),
            "manifest_sha256": _hash(payload),
            "audit_bytes": len(evidence), "audit_sha256": _hash(evidence),
        }
        raw = _encode(entry)
        _publish(root / "acceptance.json", raw, validate)
        validate()
        record("acceptance", transaction=transaction, acceptance_sha256=_hash(raw))

        def before_manifest():
            if (root / "acceptance.json").read_bytes() != raw:
                raise ValueError("changed acceptance")
            _verify_files(root, payload, root.name)
            validate()

        _publish(root / "manifest.json", payload, before_manifest)
        record("manifest_committed", transaction=transaction, manifest_sha256=_hash(payload))
        return transaction


def reconcile(root: Path, *, job=None) -> str:
    """Read only. Never issue an authorization or rebuild from orphaned files."""
    try:
        job = root.name if job is None else job
        commit = root / "acceptance.json"
        manifest = root / "manifest.json"
        if not commit.exists():
            return "INCONSISTENT" if manifest.exists() else "UNACCEPTED"
        raw = commit.read_bytes()
        entry = json.loads(raw)
        audit = (root / "audit.jsonl").read_bytes()
        n = entry["audit_bytes"]
        tx = entry["transaction"]
        if (entry["version"] != 1 or entry["synthetic"] is not True or entry["job"] != job
                or not tx or not 0 < n <= len(audit) or _hash(audit[:n]) != entry["audit_sha256"]
                or _hash(_encode(entry["result"])) != entry["result_sha256"]):
            return "INCONSISTENT"
        events = [json.loads(line) for line in audit[n:].splitlines()]
        if not events or events[0]["event"] != "acceptance":
            return "COMMIT_UNCONFIRMED"
        if any(row["job"] != job for row in events):
            return "INCONSISTENT"
        if events[0]["transaction"] != tx or events[0]["acceptance_sha256"] != _hash(raw):
            return "INCONSISTENT"
        result = entry["result"]
        artifact = root / result["artifact"]
        if (result["job"] != job or not artifact.resolve().is_relative_to(root)
                or _hash(artifact.read_bytes()) != result["artifact_sha256"]):
            return "INCONSISTENT"
        if not manifest.exists():
            return "INCONSISTENT" if any(e["event"] == "manifest_committed" for e in events) else "COMMITTED_INCOMPLETE"
        payload = manifest.read_bytes()
        if _hash(payload) != entry["manifest_sha256"]:
            return "INCONSISTENT"
        document = _verify_files(root, payload, job)
        if document["sha256"][result["artifact"]] != result["artifact_sha256"]:
            return "INCONSISTENT"
        if len(events) < 2 or events[1]["event"] != "manifest_committed":
            return "COMMITTED_INCOMPLETE"
        if events[1]["transaction"] != tx or events[1]["manifest_sha256"] != _hash(payload):
            return "INCONSISTENT"
        report = root / "report.json"
        if not report.exists():
            return "MANIFEST_COMMITTED"
        state = json.loads(report.read_bytes())
        if state["job"] != job or state["audit_sha256"] != _hash(audit):
            return "INCONSISTENT"
        if state["gate_a"] is not True or state["local_delivery_ready"] is not True:
            return "COMMITTED_INCOMPLETE"
        if not any(row["event"] == "gate" and row.get("transaction") == tx
                   and row["approved"] is True and row["gate"] == "product_complete"
                   and row["manifest_sha256"] == _hash(payload) for row in events):
            return "INCONSISTENT"
        return "COMPLETE"
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return "INCONSISTENT"


if __name__ == "__main__":
    import sys
    status = reconcile(Path(sys.argv[1]).resolve(strict=True))
    print(status)
    raise SystemExit(0 if status == "COMPLETE" else 1)
