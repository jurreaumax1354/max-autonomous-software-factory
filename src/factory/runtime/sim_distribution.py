"""Verify the simulated distribution contract without authorizing distribution."""

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
from threading import Lock
from typing import Protocol

from factory.runtime.destination_verification import (
    AuthenticatedHistory, DestinationEvent, DestinationPolicy, LocalDestinationVerifier,
)
from factory.runtime.distribution import DistributionScope, DistributionStatus, evaluate_distribution
from factory.runtime.acceptance import reconcile
from factory.runtime.local import check_package, digest


class SimResult(str, Enum):
    PASSED = "GATE_B_SIM_PASSED"
    FAILED = "GATE_B_SIM_FAILED"
    BLOCKED = "GATE_B_SIM_BLOCKED"


@dataclass(frozen=True)
class GateBSimDecision:
    result: SimResult
    reason: str
    status: str | None = None
    event_ids: tuple[str, ...] = ()
    environment: str = "SIMULATED"


@dataclass(frozen=True)
class SimAttempt:
    scope: DistributionScope
    manifest_sha256: str
    challenge: str
    factory_id: str
    artifact_name: str


class SimReceiptTrust(Protocol):
    def authentic(self, body: bytes, signature: bytes) -> bool:
        """Verify original bytes using the independently configured SIM trust binding."""


def strict_json(body: bytes):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON field")
            result[key] = value
        return result

    return json.loads(body, object_pairs_hook=unique)


def _time(value):
    result = datetime.fromisoformat(value)
    if result.tzinfo != timezone.utc:
        raise ValueError("non-UTC timestamp")
    return result


class GateBSimVerifier:
    """One sandbox attempt, pinned to immutable Factory package inputs and SIM issuer.

    A verifier is single use after an authentic correlated observation. New
    attempts receive new challenges. Persistent operational custody belongs to
    the approved systems, not this local adapter.
    """

    def __init__(self, workspace: Path, artifact_name: str, scope: DistributionScope,
                 factory_id: str, policy: DestinationPolicy, trust: SimReceiptTrust):
        self.workspace = workspace
        self.policy = policy
        self.trust = trust
        self.lock = Lock()
        self.consumed = False
        if (scope.destination != policy.destination or not scope.destination.startswith("max-sim:")
                or not factory_id.strip() or factory_id == policy.issuer
                or Path(artifact_name).name != artifact_name or artifact_name in {"", ".", ".."}):
            raise ValueError("invalid simulation binding")
        manifest_digest = digest(workspace / "manifest.json")
        self.attempt = SimAttempt(scope, manifest_digest, token_hex(24), factory_id, artifact_name)
        if not self._package_matches():
            raise ValueError("Factory package does not match simulation scope")

    def _package_matches(self) -> bool:
        if reconcile(self.workspace, job=self.attempt.scope.job_id) != "COMPLETE":
            return False
        attempt = self.attempt
        scope = attempt.scope
        raw = (self.workspace / "manifest.json").read_bytes()
        manifest = strict_json(raw)
        entries = manifest["sha256"]
        return (
            sha256(raw).hexdigest() == attempt.manifest_sha256
            and manifest["job"] == scope.job_id and manifest["project"] == scope.product_id
            and manifest["version"] == scope.release_candidate and manifest["target"] == scope.platform
            and entries[attempt.artifact_name] == scope.package_sha256
            and check_package(self.workspace, entries)
        )

    def evaluate(self, body: bytes, signature: bytes) -> GateBSimDecision:
        blocked = SimResult.BLOCKED
        with self.lock:
            if self.consumed:
                return GateBSimDecision(blocked, "receipt_replayed")
            if not body or len(body) > 64 * 1024 or not signature or len(signature) > 4096:
                return GateBSimDecision(blocked, "missing_or_oversized_receipt")
            try:
                if not self.trust.authentic(body, signature):
                    return GateBSimDecision(blocked, "untrusted_receipt")
                data = strict_json(body)
                try:
                    package_matches = self._package_matches()
                except (OSError, KeyError, ValueError, TypeError):
                    package_matches = False
                if not package_matches:
                    return GateBSimDecision(blocked, "package_or_manifest_changed")
                attempt = self.attempt
                scope = attempt.scope
                policy = self.policy
                if (type(data["version"]) is not int or data["version"] != 1
                        or data["environment"] != "SIMULATED" or data["issuer"] != policy.issuer
                        or data["scope"] != asdict(scope)
                        or data["factory_id"] != attempt.factory_id
                        or data["manifest_sha256"] != attempt.manifest_sha256
                        or data["challenge"] != attempt.challenge
                        or data["policy"] != policy.approval_reference):
                    return GateBSimDecision(blocked, "receipt_binding_mismatch")
                observed, expires = _time(data["observed_at"]), _time(data["expires_at"])
                now = datetime.now(timezone.utc)
                if not observed <= now < min(expires, observed + policy.max_observation_age):
                    return GateBSimDecision(blocked, "stale_receipt")
                events = data["events"]
                if not isinstance(events, list) or not 1 <= len(events) <= 12:
                    return GateBSimDecision(blocked, "invalid_history")
                # Rollback is deliberately not a member of the existing external enum.
                rollback = events[-1] if events[-1]["status"] == "rollback" else None
                if rollback is not None:
                    events = events[:-1]
                    if (not events or events[-1]["status"] not in {"accepted", "published"}
                            or not rollback["id"] or rollback["id"] in {e["id"] for e in events}
                            or rollback["submission_id"] != events[-1]["submission_id"]
                            or not _time(events[-1]["occurred_at"])
                            <= _time(rollback["occurred_at"]) <= observed):
                        return GateBSimDecision(blocked, "invalid_rollback")
                history = AuthenticatedHistory(
                    scope, policy.issuer, policy.approval_reference, data["package_validation"],
                    data["account_eligibility"], data["declarations"], data["authorization"],
                    observed, expires, tuple(
                        DestinationEvent(scope, policy.issuer, event["id"], DistributionStatus(event["status"]),
                                         _time(event["occurred_at"]), event["submission_id"])
                        for event in events
                    ),
                )

                class ReceiptSource:
                    def read_verified(self, requested):
                        return history if requested == scope else None

                verifier = LocalDestinationVerifier(self.workspace / attempt.artifact_name,
                                                    policy, ReceiptSource())
                review = verifier.review(scope)
                if review.reason not in {"verified_history", "validation_only"}:
                    return GateBSimDecision(blocked, review.reason)
                failure = data["simulation"]["failure"]
                if failure is not None and (failure != "simulated_publication_failed"
                        or review.status is not DistributionStatus.ACCEPTED or rollback):
                    return GateBSimDecision(blocked, "invalid_simulation_failure")
                if (data["simulation"]["model"] != "max-sim-distribution@1"
                        or data["simulation"]["replay_verified"] is not True):
                    return GateBSimDecision(blocked, "unverified_simulation_provenance")
                self.consumed = True
                if rollback:
                    return GateBSimDecision(SimResult.FAILED, "simulated_rollback", "rollback",
                                            (*review.event_ids, rollback["id"]))
                if failure:
                    return GateBSimDecision(SimResult.FAILED, failure, review.status.value, review.event_ids)
                result = evaluate_distribution(scope, verifier)
                state = review.status.value
                if result.approved:
                    return GateBSimDecision(SimResult.PASSED, "simulated_completion_verified",
                                            state, review.event_ids)
                if review.status is DistributionStatus.REJECTED:
                    return GateBSimDecision(SimResult.FAILED, "destination_rejected", state, review.event_ids)
                return GateBSimDecision(blocked, "simulated_completion_not_established", state, review.event_ids)
            except Exception:
                # Malformed or unavailable trust results never open a gate.
                return GateBSimDecision(blocked, "invalid_or_unavailable_receipt")
