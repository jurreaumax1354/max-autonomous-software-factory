"""Implementation Control inventory for the trusted local runtime."""

from dataclasses import dataclass
from enum import Enum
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


# Only first-party implementations registered by this checkout. Neither a new
# descriptor nor a per-job result automatically changes declared maturity.
SCAFFOLDS = MappingProxyType({
    "unit-converter@1": Component("1", ProductionTier.MICRO, "local-python", Maturity.IMPLEMENTED),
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
