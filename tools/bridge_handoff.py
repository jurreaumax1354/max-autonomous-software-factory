"""In-process MAX-BRIDGE test boundary. No transport, operational grant or Gate B.

The operator supplies a trusted private local SQLite journal and an independently
pinned integration_readiness.candidate. Caller authentication is an opaque
in-memory capability scoped to that fixture; receipt authentication is exact
issuer-journal readback, not a portable signature or proof of remote identity.
"""
from contextlib import closing
import sqlite3
from time import time
from uuid import uuid4

from factory.runtime.acceptance import _encode, _hash
from factory.runtime.product_intake import _digest
from factory.runtime.sim_distribution import strict_json


def _request(candidate, target, pin, archive, manifest):
    if _digest(candidate) != pin or target not in ("web", "web+pwa"):
        raise ValueError("unapproved candidate or destination")
    handoff = candidate["handoff"]
    binding = candidate["binding"]
    scope = handoff["candidate"]
    if (candidate["contract"] != "factory-bridge-review/v1"
            or candidate["synthetic_authorization"] is not True or candidate["grant_reusable"] is not False
            or any(handoff[k] is not False for k in ("authorized", "transferred", "accepted"))
            or binding["provider"] != "synthetic-factory-provider"
            or _digest(binding) != candidate["binding_sha256"]
            or not target == binding["target"] == scope["destination"] == scope["platform"]
            or not _hash(archive) == binding["artifact_sha256"] == scope["package_sha256"]
            or not _hash(manifest) == binding["manifest_sha256"] == handoff["manifest_sha256"]
            or scope["product_id"] != binding["product"] or scope["release_candidate"] != binding["version"]
            or scope["build_id"] != binding["plan"] or scope["job_id"] != binding["job"]):
        raise ValueError("unmatched synthetic handoff")
    return dict(contract="synthetic-bridge-handoff/v1", issuer="fixture:bridge", target=target,
                destination="fixture:" + target, binding_sha256=candidate["binding_sha256"],
                candidate_sha256=pin, artifact_sha256=binding["artifact_sha256"],
                manifest_sha256=binding["manifest_sha256"], external_distribution=False)


class SyntheticHandoff:
    """One scoped fixture per reviewed candidate. Journal survives fixture restart."""

    def __init__(self, journal, target, pin):
        self._journal = journal
        self._target = target
        self._pin = pin
        self._capability = object()
        with closing(sqlite3.connect(journal)) as db:
            db.execute("CREATE TABLE IF NOT EXISTS attempts (id TEXT, attempt INTEGER, "
                       "receipt BLOB NOT NULL, PRIMARY KEY (id, attempt))")

    def fixture_access(self):
        """Test harness only. Do not expose the issuer object to clients."""
        return self._capability

    def revoke(self):
        self._capability = None

    def _authenticate(self, access):
        if access is None or access is not self._capability:
            raise PermissionError("invalid local capability")

    def submit(self, access, candidate, archive, manifest, *, scenario="accepted"):
        self._authenticate(access)
        request = _request(candidate, self._target, self._pin, archive, manifest)
        if scenario not in ("accepted", "rejected", "not_delivered", "unknown"):
            raise ValueError("unknown fixture outcome")
        # Derive the key from the reviewed scope, never from transport metadata.
        key = request["binding_sha256"]
        with closing(sqlite3.connect(self._journal)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            self._authenticate(access)
            prior = db.execute("SELECT receipt FROM attempts WHERE id=? ORDER BY attempt DESC LIMIT 1",
                               (key,)).fetchone()
            attempt = 1
            if prior:
                previous = strict_json(prior[0])
                if (previous["request"] != request or previous["status"] != "not_delivered"
                        or previous["attempt"] != 1):
                    raise ValueError("duplicate or uncertain handoff; reconcile without dispatch")
                attempt += 1
            now = time()
            receipt = dict(request=request, id=key, attempt=attempt, status=scenario,
                           receipt_id=uuid4().hex, issued=now, expires=now + 300)
            db.execute("INSERT INTO attempts VALUES (?,?,?)", (key, attempt, _encode(receipt)))
        return receipt

    def verify(self, access, candidate, archive, manifest, receipt):
        """Non-consuming status read. A positive observation is never permission."""
        self._authenticate(access)
        request = _request(candidate, self._target, self._pin, archive, manifest)
        with closing(sqlite3.connect(self._journal)) as db:
            row = db.execute("SELECT receipt FROM attempts WHERE id=? ORDER BY attempt DESC LIMIT 1",
                             (request["binding_sha256"],)).fetchone()
        if not row or row[0] != _encode(receipt):
            raise ValueError("unrecognized or superseded receipt")
        observed = strict_json(row[0])
        if observed["request"] != request or not observed["issued"] <= time() < observed["expires"]:
            raise ValueError("wrong scope or stale receipt")
        self._authenticate(access)
        return observed["status"]
