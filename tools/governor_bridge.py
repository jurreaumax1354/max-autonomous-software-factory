"""Offline bridge v1 exercise. No owner inputs, transport, or operational mode."""

from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from factory.runtime.authorization import AuthorizationRequest, ProviderDecision
from factory.runtime.bemax_interop import FactoryInbox, Submission
from factory.runtime.icv_inspection import ACTION, ENVIRONMENT, IDENTITY
from factory.runtime.local import PRINCIPALS, digest
from tools.bemax_factory_fixture import (
    JOB, PEER, SCOPE, SyntheticProvider, SyntheticResolver, fixture_inspection, prepared,
)
from tools.owner_attestations import fingerprint

# Closed, independently selected fixture profile. Never derive permissions from
# incoming actions or automatically inherit future additions to PRINCIPALS.
STAGES = ("initialize", "generate", "build", "test", "inventory", "qualify", "package", "complete")
EXECUTORS = {**{name: PRINCIPALS[name] for name in STAGES},
             "submit": PEER, "start": PEER, "result": PEER, ACTION: IDENTITY}
PROVIDER = "synthetic-factory-provider"


def scope():
    submission = Submission.parse(prepared())
    return {
        "version": 1, "classification": "SYNTHETIC_ONLY",
        "issuer": "synthetic-governor", "principal": "synthetic-governor-principal",
        "authority": ["AUTH-1", "AUTH-2"], "grant_reference": submission.grant_reference,
        "caller": PEER, "request_sha256": submission.fingerprint(),
        "request_id": submission.request_id, "correlation_id": submission.correlation_id,
        "job": JOB, "product": submission.product_id, "product_version": submission.product_version,
        "project": SCOPE.project_id, "repository": "synthetic:queue-planner",
        "revision": submission.scaffold, "tier": submission.tier, "targets": [submission.target],
        "environment": ENVIRONMENT, "audience": "synthetic-factory-inbox",
        "actions": dict(EXECUTORS), "assignment": asdict(SCOPE),
        "limits": {"jobs": 1, "icv_input_bytes": 1048576, "icv_timeout_seconds": 2,
                   "max_spend_usd": 0, "external_distribution": False},
        "revocation_reference": "synthetic:withdrawal:" + JOB,
    }


class SyntheticBridge:
    """Single sequential attempt; terminal on uncertainty. Used only by this harness."""

    job = JOB

    def __init__(self, root):
        self.root = root.resolve()
        self.source = SyntheticProvider(self.root, inspect_archive=True)
        self.attempt = uuid4().hex
        self.events = []
        self.stopped = False
        self.issued = datetime.now(timezone.utc)
        self.expiry = self.issued + timedelta(minutes=2)

    @property
    def acceptance_fence(self):
        return self.source.acceptance_fence

    def acceptance_scope(self, decision_id, result):
        event = self.events[-1]
        expected = scope()
        if (self.stopped or event.get("decision") != decision_id or event["action"] != "package"
                or event["observation"]["scope"] != expected
                or result["job"] != expected["job"] or result["project"] != expected["project"]
                or result["product"] != expected["product"] or result["version"] != expected["product_version"]
                or result["scaffold"] != expected["revision"] or result["tier"] != expected["tier"]
                or [result["target"]] != expected["targets"] or result["assignment"] != expected["assignment"]):
            raise ValueError("bridge acceptance scope mismatch")
        return event["observation"]

    def _snapshot(self, request, challenge):
        # Stand-in for separately pinned owner evidence, never an authentication
        # mechanism. No caller-provided evidence or operational secrets accepted.
        decision = self.source.decide(request)
        observation = {
            "scope": scope(), "challenge": challenge, "decision": "synthetic:" + challenge,
            "audit": "fixture-evidence:" + challenge, "provider": decision.provider_id,
            "source_decision": decision.decision_id, "source_audit": decision.evidence_reference,
            "issued": self.issued.isoformat(), "expires": self.expiry.isoformat(),
            "observed": datetime.now(timezone.utc).isoformat(),
            "revocation": "REVOKED" if decision.revoked else "CURRENT",
        }
        return decision, observation, fingerprint(observation)

    def decide(self, request):
        """Translate one exact observation; Factory check_provider validates the return."""
        sequence = len(self.events) + 1
        challenge = f"{self.attempt}:{sequence}"
        event = {"sequence": sequence, "at": datetime.now(timezone.utc).isoformat(),
                 "action": request.action if request.action in EXECUTORS else "unsupported",
                 "outcome": "deny", "reason": "invalid_scope"}
        self.events.append(event)
        try:
            actor = EXECUTORS.get(request.action)
            expected = AuthorizationRequest(JOB, SCOPE.project_id, actor, actor,
                                            request.action, str(self.root / JOB))
            if (self.stopped or not actor or type(request) is not AuthorizationRequest
                    or type(request.version) is not int or request != expected):
                raise PermissionError("scope or attempt invalid")
            event["request"] = {**asdict(request), "resource": "synthetic-workspace/" + JOB}
            event["reason"] = "provider_unavailable"
            decision, proof, pin = self._snapshot(request, challenge)
            event["reason"] = "unverified_decision"
            now = datetime.now(timezone.utc)
            if (type(decision) is not ProviderDecision or type(decision.version) is not int
                    or decision.version != 1 or type(decision.request) is not AuthorizationRequest
                    or type(decision.request.version) is not int or decision.request != request
                    or decision.provider_id != PROVIDER or decision.outcome != "allow"
                    or decision.decision_id != f"synthetic:{request.action}:{self.source.sequence}"
                    or decision.evidence_reference != "fixture-evidence:" + request.action
                    or type(proof) is not dict or fingerprint(proof) != pin):
                raise PermissionError("unverified evidence")
            observed = datetime.fromisoformat(proof["observed"])
            if (observed.tzinfo is not timezone.utc or not self.issued <= observed <= now
                    or now - observed > timedelta(seconds=5) or now >= self.expiry):
                event["reason"] = "stale"
                raise PermissionError("stale snapshot")
            required = {
                "scope": scope(), "challenge": challenge, "decision": "synthetic:" + challenge,
                "audit": "fixture-evidence:" + challenge, "provider": PROVIDER,
                "source_decision": decision.decision_id, "source_audit": decision.evidence_reference,
                "issued": self.issued.isoformat(), "expires": self.expiry.isoformat(),
                "observed": proof["observed"], "revocation": "CURRENT",
            }
            event["evidence_sha256"] = pin
            if decision.revoked is True or proof.get("revocation") == "REVOKED":
                event.update(reason="revoked", revocation_reference=required["scope"]["revocation_reference"])
                if fingerprint({**required, "revocation": "REVOKED"}) == pin:
                    event["observation"] = proof
                raise PermissionError("revoked")
            if (fingerprint(required) != pin or decision.revoked is not False
                    or decision.active is not True or decision.local_only is not True
                    or type(decision.max_spend_usd) is not int or decision.max_spend_usd != 0
                    or decision.effective_at.tzinfo is not timezone.utc
                    or decision.expires_at.tzinfo is not timezone.utc
                    or not decision.effective_at <= now < decision.expires_at):
                raise PermissionError("unsupported decision")
            normalized = replace(decision, decision_id=required["decision"],
                                 evidence_reference=required["audit"],
                                 effective_at=max(self.issued, decision.effective_at),
                                 expires_at=min(self.expiry, decision.expires_at))
            event.update(outcome="allow", reason="translated", decision=normalized.decision_id,
                         audit=normalized.evidence_reference, observation=proof,
                         valid_until=normalized.expires_at.isoformat())
            return normalized
        finally:
            if event["outcome"] != "allow":
                self.stopped = True


def exercise(bridge):
    """Run the real local inbox and inspection with no distribution handler."""
    inbox = FactoryInbox(bridge.root, SyntheticResolver(bridge), inspection=fixture_inspection())
    proposal = prepared()
    ack = inbox.submit(PEER, proposal)
    result = {}
    if ack["accepted"]:
        inbox.run_next()
        if not bridge.stopped:
            result = inbox.read(PEER, JOB, proposal["correlation_id"], result=True)
    workspace = bridge.root / JOB
    audit = workspace / "audit.jsonl"
    events = []
    if audit.exists():
        for line in audit.read_text().splitlines():
            try:
                row = json.loads(line)
                if not isinstance(row, dict) or row.get("job") != JOB or "event" not in row:
                    raise ValueError("invalid job audit")
            except ValueError:
                events.append({"event": "invalid_audit"})
                result = {}
                break
            if row["event"] in ("icv_authorization", "icv_failure", "icv_result", "authorization"):
                events.append({key: row[key] for key in (
                    "event", "phase", "action", "allowed", "decision_id", "evidence_reference",
                    "reason", "error", "result") if key in row})
    trace = {
        "version": 1, "classification": "SYNTHETIC_ONLY", "operational": False,
        "attempt": bridge.attempt, "scope": scope(), "checks": bridge.events,
        "acknowledged": ack["accepted"], "factory_events": events,
        "audit_sha256": digest(audit) if audit.exists() else None,
        "result_accepted": result.get("state") == "completed" and "manifest" in result,
        "manifest": result.get("manifest"), "artifact": result.get("artifact"),
    }
    return {"trace": trace, "sha256": fingerprint(trace)}


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        evidence = exercise(SyntheticBridge(Path(directory)))
        print(json.dumps(evidence, indent=2))
        raise SystemExit(0 if evidence["trace"]["result_accepted"] else 1)
