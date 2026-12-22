"""Local Gate B verification of normalized, authenticated destination evidence.

This module has no destination connector. An owner-approved integration must
authenticate each history and attest current authority, account and policy.
"""

import re
from dataclasses import dataclass, fields
from datetime import datetime, timedelta, timezone
from hashlib import file_digest
from pathlib import Path
from typing import Protocol

from factory.runtime.distribution import (
    DistributionScope, DistributionStatus as Status, VerifiedDistributionSnapshot,
)


@dataclass(frozen=True)
class DestinationPolicy:
    destination: str
    platform: str
    profile_version: str
    issuer: str
    approval_reference: str
    required_status: Status
    max_observation_age: timedelta


@dataclass(frozen=True)
class DestinationEvent:
    scope: DistributionScope
    issuer: str
    id: str
    status: Status
    occurred_at: datetime
    submission_id: str | None = None


@dataclass(frozen=True)
class AuthenticatedHistory:
    """Normalized verifier result; strings received from a destination are not trust."""

    scope: DistributionScope
    issuer: str
    approval_reference: str
    package_validation: str
    account_eligibility: str
    declarations: str
    authorization: str
    observed_at: datetime
    expires_at: datetime
    events: tuple[DestinationEvent, ...]


class ApprovedHistorySource(Protocol):
    def read_verified(self, scope: DistributionScope) -> AuthenticatedHistory | None:
        """Authenticate the complete history and expiry, duplicates included.

        Attest current owner approval, exact package, now-valid eligible
        account and declarations, and the AUTH-4 grant and outcome attribution
        for the authorized action. Return None if provenance, coverage, current
        authority or revocation cannot be verified. No writes are permitted.
        """


@dataclass(frozen=True)
class DestinationReview:
    reason: str
    status: Status | None = None
    event_ids: tuple[str, ...] = ()
    snapshot: VerifiedDistributionSnapshot | None = None


_PREDECESSORS = {
    Status.VALIDATED: {None},
    Status.SUBMITTED: {Status.VALIDATED},
    Status.PROCESSING: {Status.SUBMITTED},
    Status.ACCEPTED: {Status.SUBMITTED, Status.PROCESSING},
    Status.REJECTED: {Status.SUBMITTED, Status.PROCESSING},
    Status.PUBLISHED: {Status.ACCEPTED},
}


def _present(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _utc(value: object) -> bool:
    return isinstance(value, datetime) and value.tzinfo is timezone.utc


class LocalDestinationVerifier:
    """Adapt trusted, read-only observations to the existing Gate B evaluator."""

    def __init__(self, path: Path, policy: DestinationPolicy, source: ApprovedHistorySource):
        self.path = path
        self.policy = policy
        self.source = source

    def review(self, scope: DistributionScope) -> DestinationReview:
        policy = self.policy
        if (type(scope) is not DistributionScope
                or not all(_present(getattr(scope, field.name)) for field in fields(DistributionScope))
                or not re.fullmatch(r"[0-9a-f]{64}", scope.package_sha256)
                or type(policy) is not DestinationPolicy
                or (scope.destination, scope.platform, scope.profile_version)
                != (policy.destination, policy.platform, policy.profile_version)
                or not _present(policy.issuer) or not _present(policy.approval_reference)
                or type(policy.required_status) is not Status
                or policy.required_status not in (Status.ACCEPTED, Status.PUBLISHED)
                or not isinstance(policy.max_observation_age, timedelta)
                or policy.max_observation_age <= timedelta(0)):
            return DestinationReview("invalid_destination_binding")
        try:
            if not self.path.is_file():
                return DestinationReview("package_unavailable")
            with self.path.open("rb") as package:
                actual_digest = file_digest(package, "sha256").hexdigest()
        except OSError:
            return DestinationReview("package_unavailable")
        if actual_digest != scope.package_sha256:
            return DestinationReview("package_digest_mismatch")
        try:
            history = self.source.read_verified(scope)
        except Exception:
            return DestinationReview("trusted_history_unavailable")
        if history is None:
            return DestinationReview("trusted_history_unavailable")
        if (type(history) is not AuthenticatedHistory or type(history.scope) is not DistributionScope
                or history.scope != scope or history.issuer != policy.issuer
                or history.approval_reference != policy.approval_reference):
            return DestinationReview("history_scope_or_trust_mismatch")
        now = datetime.now(timezone.utc)
        if (not _utc(history.observed_at) or not _utc(history.expires_at)
                or not history.observed_at <= now < history.expires_at
                or now - history.observed_at >= policy.max_observation_age):
            return DestinationReview("invalid_history_window")
        refs = (history.package_validation, history.account_eligibility,
                history.declarations, history.authorization)
        if type(history.events) is not tuple or not history.events or not all(map(_present, refs)):
            return DestinationReview("incomplete_history")

        seen: dict[str, DestinationEvent] = {}
        last = None
        submission = None
        for event in history.events:
            if (type(event) is not DestinationEvent or type(event.scope) is not DistributionScope
                    or event.scope != scope or event.issuer != policy.issuer
                    or not _present(event.id) or type(event.status) is not Status
                    or not _utc(event.occurred_at) or event.occurred_at > history.observed_at):
                return DestinationReview("invalid_outcome")
            if event.id in seen:
                if seen[event.id] != event:
                    return DestinationReview("conflicting_outcome_id")
                continue
            previous = last.status if last is not None else None
            if (previous not in _PREDECESSORS.get(event.status, set())
                    or (last is not None and event.occurred_at < last.occurred_at)):
                return DestinationReview("conflicting_or_unordered_history")
            if event.status is Status.VALIDATED:
                if event.submission_id is not None:
                    return DestinationReview("validation_contains_submission")
            elif event.status is Status.SUBMITTED:
                if not _present(event.submission_id):
                    return DestinationReview("missing_submission_id")
                submission = event
            elif submission is None or event.submission_id != submission.submission_id:
                return DestinationReview("submission_mismatch")
            seen[event.id] = last = event

        assert last is not None
        if submission is None:
            return DestinationReview("validation_only", last.status, tuple(seen))
        # Remaining freshness is bounded by both the approved policy and the source.
        expires = history.observed_at + min(
            history.expires_at - history.observed_at, policy.max_observation_age,
        )
        snapshot = VerifiedDistributionSnapshot(
            scope, *refs, submission.id, last.id, policy.approval_reference,
            submission.submission_id, last.submission_id, last.status, policy.required_status,
            history.observed_at, expires,
        )
        return DestinationReview("verified_history", last.status, tuple(seen), snapshot)

    def read_current(self, scope: DistributionScope) -> VerifiedDistributionSnapshot | None:
        return self.review(scope).snapshot
