"""Delivery package, release and independent gate interfaces."""

from dataclasses import dataclass
from enum import Enum
from typing import Protocol

from factory.core.models import ProjectId
from factory.intelligence.contracts import Evidence


class Gate(str, Enum):
    PRODUCT_COMPLETE = "product_complete"
    DISTRIBUTION_COMPLETE = "distribution_complete"


@dataclass(frozen=True)
class Artifact:
    name: str
    reference: str


@dataclass(frozen=True)
class ArtifactManifest:
    project_id: ProjectId
    artifacts: tuple[Artifact, ...]


@dataclass(frozen=True)
class ProductDeliveryPackage:
    manifest: ArtifactManifest
    evidence: tuple[Evidence, ...]


@dataclass(frozen=True)
class ReleaseManifest:
    manifest: ArtifactManifest
    version: str
    destination: str


@dataclass(frozen=True)
class GateDecision:
    gate: Gate
    approved: bool
    evidence: tuple[Evidence, ...]


class GateEvaluator(Protocol):
    def evaluate(self, gate: Gate, package: ProductDeliveryPackage) -> GateDecision:
        """Evaluate a specific gate against the package and available evidence."""


class PlatformAdapter(Protocol):
    def distribute(self, manifest: ReleaseManifest) -> Evidence:
        """Distribute only after the caller has established authorization."""
