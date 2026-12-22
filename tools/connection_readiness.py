"""Offline comparison of owner references and review observations. Never authorizes."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re

from factory.runtime.sim_distribution import strict_json


PROFILE = Path(__file__).resolve().parents[1] / "config/nonproduction-readiness.json"
FIXED = {"version": 1, "enabled": False, "environment": "nonproduction",
         "max_spend_usd": 0, "external_distribution": False}
# Reference IDs only. No URLs, filesystem access via references, or credential slots.
FIELDS = {
    "beemax": "caller transport audience request_integrity result_store",
    "icvs": "identity capability workflow step assignment lease attestation",
    "portal": "environment_id executor_binding resource_policy isolation_control",
    "governor": "provider binding principal job project repository workspace action grant revocation_source",
    "sim": "destination issuer transport trust_anchor key_policy receipt_store",
    "factory": "endpoint custodian audit_store replay_store retention_policy recovery_witness",
}
FIXTURE_REFS = {
    "sim-fixture-worker", "max-sim:local-distribution", "synthetic-icv-inspector",
    "synthetic-factory-provider", "synthetic-beemax", "synthetic-interop-grant",
    "local-synthetic-policy@1", "synthetic-local-stdio", "factory-fixture",
}
CHECKS = {
    "isolated": False, "authenticated": True, "identity_active": True,
    "assignment_running": True, "grant_revoked": False, "key_revoked": False,
    "transport_ok": True, "readback_ok": True, "custody_complete": True,
}


def validate(profile):
    if type(profile) is not dict or set(profile) != FIXED.keys() | FIELDS.keys():
        raise ValueError("unexpected profile shape")
    for key, value in FIXED.items():
        if type(profile[key]) is not type(value) or profile[key] != value:
            raise ValueError(f"invalid disabled profile: {key}")
    for group, names in FIELDS.items():
        pins = profile[group]
        if type(pins) is not dict or set(pins) != {"approval", *names.split()}:
            raise ValueError(f"unexpected fields: {group}")
        for field, ref in pins.items():
            if ref is not None and (not isinstance(ref, str) or not re.fullmatch(
                    r"[A-Za-z0-9][A-Za-z0-9:_.-]{0,127}", ref)):
                raise ValueError(f"invalid reference: {group}.{field}")


def review(profile, observation=None):
    """Identify gaps only. Even matching offline records cannot establish trust."""
    validate(profile)
    gaps = []
    for group in FIELDS:
        for field, ref in profile[group].items():
            if ref is None:
                gaps.append(f"missing:{group}.{field}")
            elif ref in FIXTURE_REFS:
                gaps.append(f"unsafe:{group}.{field}")
    if profile["beemax"]["audience"] != profile["factory"]["endpoint"]:
        gaps.append("mismatch:factory.audience")
    issuer = profile["sim"]["issuer"]
    if issuer and issuer == profile["factory"]["endpoint"]:
        gaps.append("unsafe:sim.issuer")
    if observation is None:
        gaps.append("missing:observation")
    else:
        if type(observation) is not dict or set(observation) != {
                *CHECKS, "observed", "grant_expires_at", "lease_expires_at"}:
            raise ValueError("invalid observation")
        actual = observation["observed"]
        validate(actual)
        for group in FIELDS:
            for field, expected in profile[group].items():
                if actual[group][field] != expected:
                    gaps.append(f"mismatch:{group}.{field}")
        for field, required in CHECKS.items():
            if observation[field] is not required:
                gaps.append(f"unsafe:{field}")
        now = datetime.now(timezone.utc)
        for field in ("grant_expires_at", "lease_expires_at"):
            try:
                expiry = datetime.fromisoformat(observation[field])
                if expiry.tzinfo is not timezone.utc or expiry <= now:
                    gaps.append(f"expired_or_non_utc:{field}")
            except (ValueError, TypeError):
                gaps.append(f"invalid:{field}")
    return {"activation": "DISABLED", "operational_verification": "NOT_PERFORMED",
            "discrepancies": gaps}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", type=Path, default=PROFILE)
    parser.add_argument("--observation", type=Path)
    args = parser.parse_args()
    try:
        result = review(strict_json(args.profile.read_bytes()),
                        strict_json(args.observation.read_bytes()) if args.observation else None)
    except (OSError, ValueError) as exc:
        parser.error(f"disabled: invalid review input ({type(exc).__name__})")
    print(json.dumps(result, indent=2))
    return 1 if result["discrepancies"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
