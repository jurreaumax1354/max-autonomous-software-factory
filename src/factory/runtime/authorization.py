"""Factory-side v1 binding contract; no provider or transport is supplied here."""

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal, Protocol

from factory.core.models import JobId, ProjectId


@dataclass(frozen=True)
class AuthorizationRequest:
    job_id: JobId
    project_id: ProjectId
    principal: str
    executor: str
    action: str
    resource: str
    version: Literal[1] = 1


@dataclass(frozen=True)
class ProviderDecision:
    """Normalized result from a trusted connector, not a provider wire format."""

    request: AuthorizationRequest
    provider_id: str
    decision_id: str
    evidence_reference: str
    outcome: Literal["allow", "deny"]
    active: bool
    revoked: bool
    effective_at: datetime
    expires_at: datetime
    local_only: bool
    max_spend_usd: int
    version: Literal[1] = 1


class AuthorizationProviderV1(Protocol):
    def decide(self, request: AuthorizationRequest) -> ProviderDecision:
        """Obtain a current authoritative decision, including grant revocation."""


@dataclass(frozen=True)
class AuthorizationCheck:
    allowed: bool
    reason: str
    provider_id: str | None = None
    decision_id: str | None = None
    evidence_reference: str | None = None


def _reference(value: object) -> bool:
    return (isinstance(value, str) and 0 < len(value) <= 256
            and value.isascii() and all(c.isalnum() or c in "._:-/" for c in value))


def check_provider(
    provider: AuthorizationProviderV1, provider_id: str, request: AuthorizationRequest,
) -> AuthorizationCheck:
    """Validate a fresh decision from the explicitly configured connector."""
    try:
        decision = provider.decide(request)
    except Exception:
        return AuthorizationCheck(False, "provider_unavailable")
    if (not isinstance(decision, ProviderDecision)
            or type(decision.version) is not int or decision.version != 1
            or decision.provider_id != provider_id
            or not all(_reference(value) for value in (
                decision.provider_id, decision.decision_id, decision.evidence_reference,
            ))):
        return AuthorizationCheck(False, "invalid_provider_evidence")
    if type(decision.request) is not AuthorizationRequest or decision.request != request:
        return AuthorizationCheck(False, "scope_mismatch")
    refs = (decision.provider_id, decision.decision_id, decision.evidence_reference)
    if decision.outcome == "deny":
        return AuthorizationCheck(False, "provider_denied", *refs)
    if (decision.outcome != "allow" or decision.active is not True
            or decision.revoked is not False
            or decision.local_only is not True or type(decision.max_spend_usd) is not int
            or decision.max_spend_usd != 0):
        return AuthorizationCheck(False, "invalid_or_nonlocal_grant", *refs)
    start, end = decision.effective_at, decision.expires_at
    if (not isinstance(start, datetime) or not isinstance(end, datetime)
            or start.tzinfo is not timezone.utc or end.tzinfo is not timezone.utc):
        return AuthorizationCheck(False, "invalid_validity_window", *refs)
    if not start <= datetime.now(timezone.utc) < end:
        return AuthorizationCheck(False, "outside_validity_window", *refs)
    return AuthorizationCheck(True, "provider_allowed", *refs)
