"""Qualification, bounded repair and authorization contracts."""

from dataclasses import dataclass
from enum import Enum
from typing import Protocol

from factory.core.models import JobId
from factory.intelligence.contracts import Evidence


class CheckKind(str, Enum):
    REQUIREMENTS = "requirements"
    TEST = "test"
    BUILD = "build"
    SECURITY = "security"


@dataclass(frozen=True)
class CheckResult:
    kind: CheckKind
    passed: bool
    evidence: tuple[Evidence, ...]


@dataclass(frozen=True)
class RepairPolicy:
    max_attempts: int

    def __post_init__(self) -> None:
        if type(self.max_attempts) is not int or self.max_attempts < 0:
            raise ValueError("max_attempts must be a non-negative integer")


@dataclass(frozen=True)
class ExecutionRecord:
    job_id: JobId
    action: str
    outcome: str
    evidence: tuple[Evidence, ...]


class Qualifier(Protocol):
    def qualify(self, job_id: JobId) -> tuple[CheckResult, ...]:
        """Return evidence-backed qualification results."""


class PermissionBoundary(Protocol):
    def permits(self, principal: str, action: str, resource: str) -> bool:
        """Decide whether an action is authorized."""


class AuditSink(Protocol):
    def record(self, record: ExecutionRecord) -> None:
        """Persist an execution record."""
