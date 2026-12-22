"""Identity and lifecycle vocabulary shared by factory contracts."""

from dataclasses import dataclass
from enum import Enum
from typing import NewType

FactoryId = NewType("FactoryId", str)
ProjectId = NewType("ProjectId", str)
JobId = NewType("JobId", str)


class ProductionTier(str, Enum):
    MICRO = "micro"
    STANDARD = "standard"
    ADVANCED = "advanced"
    CONNECTED = "connected"
    ENTERPRISE_IMMERSIVE = "enterprise_immersive"


class LifecycleState(str, Enum):
    INTAKE = "intake"
    PLANNING = "planning"
    PRODUCTION = "production"
    QUALIFICATION = "qualification"
    PACKAGING = "packaging"
    PRODUCT_COMPLETE = "product_complete"
    DISTRIBUTION_COMPLETE = "distribution_complete"
    FAILED = "failed"


@dataclass(frozen=True)
class Project:
    id: ProjectId
    product_name: str
    tier: ProductionTier


@dataclass(frozen=True)
class Job:
    id: JobId
    project_id: ProjectId
    state: LifecycleState
