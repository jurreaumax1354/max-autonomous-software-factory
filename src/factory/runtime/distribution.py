"""Evaluate a destination evidence snapshot without submitting or publishing."""

import re
from dataclasses import dataclass, fields
from datetime import datetime, timezone
from enum import Enum
from typing import Protocol


class DistributionStatus(str, Enum):
    PACKAGED = "packaged"
    VALIDATED = "validated"
    SUBMITTED = "submitted"
    PROCESSING = "processing"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    PUBLISHED = "published"


@dataclass(frozen=True)
class DistributionScope:
    job_id: str
    product_id: str
    release_candidate: str
    build_id: str
    platform: str
    profile_version: str
    destination: str
    package_sha256: str


@dataclass(frozen=True)
class VerifiedDistributionSnapshot:
    """Normalized result of provider-specific verification, not a wire format."""

    scope: DistributionScope
    package_validation: str
    account_eligibility: str
    declarations: str
    authorization: str
    submission: str
    destination_outcome: str
    completion_policy: str
    submission_id: str
    outcome_submission_id: str
    status: DistributionStatus
    required_status: DistributionStatus
    observed_at: datetime
    expires_at: datetime


class DestinationEvidenceSource(Protocol):
    def read_current(self, scope: DistributionScope) -> VerifiedDistributionSnapshot | None:
        """Verify provenance, integrity and current policy and return scoped evidence.

        The trusted implementation must verify the destination response, approved
        completion policy, timely authorization and any revocation, account
        eligibility and declarations (or reviewed non-applicability). It must also
        verify the destination-specific package, exact release context, authorized
        submission and immutable references before returning. No connector is
        supplied by the local evaluator.
        """


@dataclass(frozen=True)
class DistributionEvaluation:
    approved: bool
    reason: str
    status: DistributionStatus | None = None
    evidence_references: tuple[str, ...] = ()
    scope: DistributionScope | None = None
    submission_id: str | None = None
    observed_at: datetime | None = None
    expires_at: datetime | None = None
    required_status: DistributionStatus | None = None


def _nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def evaluate_distribution(
    scope: DistributionScope, source: DestinationEvidenceSource | None = None,
) -> DistributionEvaluation:
    """Return a scoped observation from an explicitly trusted source.

    An approved result applies only to the validated scope and observation
    window. It is not distribution authority or a reusable publication grant.
    """
    if (type(scope) is not DistributionScope
            or not all(_nonempty(getattr(scope, field.name)) for field in fields(DistributionScope))
            or not re.fullmatch(r"[0-9a-f]{64}", scope.package_sha256)):
        return DistributionEvaluation(False, "invalid_release_scope")
    if source is None:
        return DistributionEvaluation(False, "destination_evidence_unavailable")
    try:
        snapshot = source.read_current(scope)
    except Exception:
        return DistributionEvaluation(False, "destination_evidence_unavailable")
    if snapshot is None:
        return DistributionEvaluation(False, "destination_evidence_unavailable")
    if (type(snapshot) is not VerifiedDistributionSnapshot
            or type(snapshot.scope) is not DistributionScope or snapshot.scope != scope):
        return DistributionEvaluation(False, "evidence_scope_mismatch")
    references = (
        snapshot.package_validation, snapshot.account_eligibility, snapshot.declarations,
        snapshot.authorization, snapshot.submission, snapshot.destination_outcome,
        snapshot.completion_policy,
    )
    if (not all(_nonempty(value) for value in references)
            or not _nonempty(snapshot.submission_id)
            or snapshot.submission_id != snapshot.outcome_submission_id
            or not isinstance(snapshot.status, DistributionStatus)
            or not isinstance(snapshot.required_status, DistributionStatus)
            or snapshot.required_status not in (DistributionStatus.ACCEPTED, DistributionStatus.PUBLISHED)):
        return DistributionEvaluation(False, "incomplete_destination_evidence")
    if (not all(isinstance(value, datetime) and value.tzinfo is timezone.utc
                for value in (snapshot.observed_at, snapshot.expires_at))
            or not snapshot.observed_at <= datetime.now(timezone.utc) < snapshot.expires_at):
        return DistributionEvaluation(False, "stale_or_invalid_destination_evidence")
    # The trusted source is responsible for approved destination mappings.
    # One observed state does not imply that a different condition was met.
    completed = snapshot.status is snapshot.required_status
    return DistributionEvaluation(
        completed,
        "destination_completion_verified" if completed else "destination_not_complete",
        snapshot.status, references, scope, snapshot.submission_id,
        snapshot.observed_at, snapshot.expires_at, snapshot.required_status,
    )
