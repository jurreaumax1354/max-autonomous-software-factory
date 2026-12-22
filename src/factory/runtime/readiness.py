"""Implementation Control inventory for the trusted local runtime."""

from dataclasses import dataclass
from enum import Enum
import re
from types import MappingProxyType
from typing import Mapping

from factory.core.models import ProductionTier


class Maturity(str, Enum):
    PLANNED = "PLANNED"
    DESIGNED = "DESIGNED"
    SCAFFOLDED = "SCAFFOLDED"
    IMPLEMENTED = "IMPLEMENTED"
    TESTED = "TESTED"
    QUALIFIED = "QUALIFIED"
    OPERATIONAL = "OPERATIONAL"
    BLOCKED = "BLOCKED"
    DEPRECATED = "DEPRECATED"
    REPLACED = "REPLACED"


@dataclass(frozen=True)
class Component:
    version: str
    tier: ProductionTier
    target: str
    maturity: Maturity
    dependencies: tuple[str, ...] = ()
    replaces: tuple[str, ...] = ()


# Only first-party implementations registered by this checkout. Neither a new
# descriptor nor a per-job result automatically changes declared maturity.
_LOCAL_DEPENDENCIES = ("Python 3.11+ standard library", "Git (workspace initialization)")
SCAFFOLDS = MappingProxyType({
    "unit-converter@1": Component(
        "1", ProductionTier.MICRO, "local-python", Maturity.IMPLEMENTED, _LOCAL_DEPENDENCIES,
    ),
    "progress-log@1": Component(
        "1", ProductionTier.STANDARD, "local-python", Maturity.IMPLEMENTED, _LOCAL_DEPENDENCIES,
    ),
    "motion-lab@1": Component(
        "1", ProductionTier.ADVANCED, "local-python", Maturity.IMPLEMENTED, _LOCAL_DEPENDENCIES,
    ),
    "loopback-relay@1": Component(
        "1", ProductionTier.CONNECTED, "local-python", Maturity.IMPLEMENTED, _LOCAL_DEPENDENCIES,
    ),
    "pose-replay@1": Component(
        "1", ProductionTier.ENTERPRISE_IMMERSIVE, "local-python", Maturity.IMPLEMENTED,
        _LOCAL_DEPENDENCIES,
    ),
    "queue-planner@1": Component(
        "1", ProductionTier.MICRO, "local-python", Maturity.IMPLEMENTED, _LOCAL_DEPENDENCIES,
    ),
    "progress-quest@1": Component(
        "1", ProductionTier.STANDARD, "local-python", Maturity.IMPLEMENTED, _LOCAL_DEPENDENCIES,
    ),
    "scene-sim@1": Component(
        "1", ProductionTier.ADVANCED, "local-python", Maturity.IMPLEMENTED, _LOCAL_DEPENDENCIES,
    ),
    "session-sync@1": Component(
        "1", ProductionTier.CONNECTED, "local-python", Maturity.IMPLEMENTED, _LOCAL_DEPENDENCIES,
    ),
    "immersive-replay@1": Component(
        "1", ProductionTier.ENTERPRISE_IMMERSIVE, "local-python", Maturity.IMPLEMENTED, _LOCAL_DEPENDENCIES,
    ),
})
_EXECUTABLE = frozenset({Maturity.IMPLEMENTED, Maturity.TESTED,
                         Maturity.QUALIFIED, Maturity.OPERATIONAL})


def select_scaffold(
    scaffold: str, tier: ProductionTier, target: str, *,
    inventory: Mapping[str, Component] = SCAFFOLDS,
) -> Component | None:
    """Select an explicitly pinned build; never follow replacement pointers."""
    item = inventory.get(scaffold)
    if (item is None or item.tier != tier or item.target != target
            or item.maturity not in _EXECUTABLE):
        return None
    return item


def tier_inventory() -> dict[str, list[str]]:
    """List runnable scaffold candidates per tier, including unsupported tiers."""
    return {
        tier.value: [key for key, item in SCAFFOLDS.items()
                     if select_scaffold(key, tier, item.target) is not None]
        for tier in ProductionTier
    }


def component_inventory(*, inventory: Mapping[str, Component] | None = None) -> dict:
    """Project the existing catalog into the readiness report; never mutate it."""
    catalog = SCAFFOLDS if inventory is None else inventory
    result = {}
    for key, item in sorted(catalog.items()):
        available = select_scaffold(key, item.tier, item.target, inventory=catalog) is not None
        candidates = [
            candidate for candidate, replacement in sorted(catalog.items())
            if candidate != key
            and replacement.version != item.version
            and key in replacement.replaces
            and select_scaffold(candidate, item.tier, item.target, inventory=catalog) is not None
        ]
        result[key] = {
            "version": item.version,
            "tier": item.tier.value,
            "target": item.target,
            "declared_maturity": item.maturity.value,
            "dependencies": list(item.dependencies),
            "declares_replacement_for": list(item.replaces),
            "scaffold_available": available,
            "compatible_replacement_candidates": candidates,
        }
    return result


def readiness_evidence(
    scaffold: str, stage_outcomes: Mapping[str, str], audit_sha256: str, *, gate_a: bool,
) -> dict:
    """Bind local qualification results to an audit digest, not registry maturity."""
    if not re.fullmatch(r"[0-9a-f]{64}", audit_sha256):
        raise ValueError("audit_sha256 must be a lowercase SHA-256 digest")
    return {
        "scaffold": scaffold,
        "scope": "local job only",
        "local_product_qualified": gate_a is True and stage_outcomes.get("complete") == "passed",
        "audit_reference": {"path": "audit.jsonl", "sha256": audit_sha256},
    }
