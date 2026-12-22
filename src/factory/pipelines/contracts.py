"""Composable production planning and orchestration interfaces."""

from dataclasses import dataclass
from typing import Protocol

from factory.core.models import Job, ProductionTier, Project


@dataclass(frozen=True)
class PipelineStage:
    name: str
    capability: str


@dataclass(frozen=True)
class PipelinePlan:
    tier: ProductionTier
    stages: tuple[PipelineStage, ...]


class PipelinePlanner(Protocol):
    def plan(self, project: Project) -> PipelinePlan:
        """Select and compose stages for a project."""


class PipelineOrchestrator(Protocol):
    def start(self, job: Job, plan: PipelinePlan) -> None:
        """Request execution; implementations define durable execution semantics."""
