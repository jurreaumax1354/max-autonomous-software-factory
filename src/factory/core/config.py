"""Load the small, non-secret configuration baseline."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from factory.core.models import FactoryId


@dataclass(frozen=True)
class FactoryConfig:
    factory_id: FactoryId
    max_repair_attempts: int


def load_config(path: Path, environment: Mapping[str, str]) -> FactoryConfig:
    """Load JSON, then apply explicit environment overrides; reject invalid input."""
    try:
        with path.open(encoding="utf-8") as stream:
            data = json.load(stream)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot load factory configuration: {path}") from exc

    if not isinstance(data, dict):
        raise ValueError("Factory configuration must be a JSON object")
    expected = {"factory_id", "max_repair_attempts"}
    if set(data) != expected:
        raise ValueError("Factory configuration must contain exactly factory_id and max_repair_attempts")

    factory_id = environment.get("FACTORY_ID", data["factory_id"])
    attempts = data["max_repair_attempts"]
    if "FACTORY_MAX_REPAIR_ATTEMPTS" in environment:
        raw_attempts = environment["FACTORY_MAX_REPAIR_ATTEMPTS"]
        if not raw_attempts.isascii() or not raw_attempts.isdecimal():
            raise ValueError("FACTORY_MAX_REPAIR_ATTEMPTS must be a non-negative integer")
        try:
            attempts = int(raw_attempts)
        except ValueError as exc:
            raise ValueError("FACTORY_MAX_REPAIR_ATTEMPTS is too large") from exc

    if not isinstance(factory_id, str) or not factory_id.strip():
        raise ValueError("factory_id must be a non-empty string")
    if type(attempts) is not int or attempts < 0:
        raise ValueError("max_repair_attempts must be a non-negative integer")
    return FactoryConfig(factory_id=FactoryId(factory_id.strip()), max_repair_attempts=attempts)
