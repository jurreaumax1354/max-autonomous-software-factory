"""Controller, capability, assignment and evidence interfaces."""

from dataclasses import dataclass
from typing import Protocol

from factory.core.models import JobId


@dataclass(frozen=True)
class Capability:
    name: str
    role: str
    description: str


@dataclass(frozen=True)
class TaskAssignment:
    job_id: JobId
    task_id: str
    capability: str
    instructions: str


@dataclass(frozen=True)
class Evidence:
    job_id: JobId
    kind: str
    reference: str


@dataclass(frozen=True)
class ExecutionReport:
    task_id: str
    status: str
    evidence: tuple[Evidence, ...]


class CapabilityRegistry(Protocol):
    def find(self, capability: str) -> tuple[Capability, ...]:
        """Return registered capabilities for a task."""


class SpecializedRole(Protocol):
    def execute(self, assignment: TaskAssignment) -> ExecutionReport:
        """Execute a task within the implementation's authorized boundary."""


class BEMAXController(Protocol):
    def assign(self, assignment: TaskAssignment) -> None:
        """Assign a task to a suitable role."""


class EvidenceSink(Protocol):
    def record(self, evidence: Evidence) -> None:
        """Record an evidence reference."""


class ReportSink(Protocol):
    def record(self, report: ExecutionReport) -> None:
        """Record an execution report."""
