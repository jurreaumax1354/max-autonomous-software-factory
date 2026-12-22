"""Offline product-intake/v1. A production-plan/v1 never schedules execution."""

import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import json
from pathlib import Path
import re

from factory.core.models import Job, JobId, LifecycleState, ProductionTier, ProjectId
from factory.intelligence.contracts import Evidence
from factory.quality.contracts import ExecutionRecord
from factory.runtime.acceptance import _encode, _hash, _publish
from factory.runtime.sim_distribution import strict_json
from factory.runtime.source_snapshot import inspect_source

IDENTITY = ("product_id", "owner", "project_id", "repository", "product_type")
REQUIRED = (*IDENTITY, "product_name", "product_version", "rights_reference")
DECLARATIONS = ("platforms", "runtime", "permissions", "capabilities", "network", "backend",
                "authentication", "storage", "licenses", "third_party", "privacy", "compliance",
                "build_requirements", "engine", "resources", "scope")
TARGETS = {
    "ios-app-store": ("iOS archive and App Store export", "Apple signing and provisioning",
                      "macOS/Xcode", "device, entitlements, privacy manifest and listing"),
    "google-play": ("AAB and listing", "upload signing", "Android bundle",
                    "bundle splits, device, Data Safety and listing"),
    "android-direct": ("installable APK", "APK signing", "Android APK",
                       "certificate, install and update on device"),
    "web": ("deployable tree and hosting guide", "no package signing", "Web",
            "responsive browsers, routing, headers and load"),
    "web+pwa": ("Web profile and cache policy", "no package signing", "Web plus worker",
                "manifest, install, offline launch, cache updates and rollback"),
}


def _digest(value):
    return _hash(_encode(value))


def _token(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}", value):
        raise ValueError("invalid identity")
    return value


def _validate(request):
    if not isinstance(request, dict) or request.get("contract") != "product-intake/v1":
        raise ValueError("unsupported intake contract")
    allowed = {*REQUIRED, *DECLARATIONS, "contract", "tier", "targets", "source_revision"}
    if len(_encode(request)) > 65536 or request.keys() - allowed:
        raise ValueError("unknown intake field")
    for key in REQUIRED:
        value = request.get(key)
        if not isinstance(value, str) or not value.strip() or not value.isprintable() or len(value) > 256:
            raise ValueError("missing or invalid " + key)
    for key in ("product_id", "project_id", "product_version"):
        _token(request[key])
    if request["product_type"] not in ("game", "micro-app"):
        raise ValueError("unknown product type")
    if "source_revision" in request:
        _token(request["source_revision"])
    if "tier" in request:
        ProductionTier(request["tier"])
    for key in DECLARATIONS:
        values = request.get(key, [])
        if not isinstance(values, list) or not all(
            isinstance(v, str) and v.strip() and v.isprintable() and len(v) <= 256 for v in values
        ):
            raise ValueError("invalid declaration: " + key)
    targets = request.get("targets")
    if (not isinstance(targets, list) or not targets
            or not all(isinstance(t, str) and t in TARGETS for t in targets)
            or len(set(targets)) != len(targets)
            or ("web+pwa" in targets and "web" not in targets)):
        raise ValueError("invalid selection; PWA requires Web")
    return {**request, "targets": sorted(targets)}


def _destination(target):
    output, signing, recipe, checks = TARGETS[target]
    return {
        "requested": True, "technically_supported": "unverified", "buildable": "unverified",
        "qualified": False, "export_ready": False, "distribution_authorized": False,
        "adapter": "package-adapter/v1:" + target, "recipe_required": recipe,
        "output": output, "signing": signing, "checks": checks,
        "metadata": ["identity", "version", "icons", "privacy declarations"]
        + (["screenshots", "localized description"] if target in ("ios-app-store", "google-play") else []),
        "blockers": ["adapter and recipe not qualified", "target evidence missing"],
    }

def _record(request, snapshot, previous, timestamp):
    tree = _digest(snapshot["files"])
    intake = {"request": request, "snapshot": snapshot, "source_sha256": tree,
              "configuration_sha256": _digest(request)}
    intake_id = _digest(intake)
    job_id = JobId("plan-" + intake_id)
    job = Job(job_id, ProjectId(request["project_id"]), LifecycleState.PLANNING)
    findings = snapshot["findings"] + ["undeclared: " + k for k in (*DECLARATIONS, "tier")
                                       if k not in request]
    if not request.get("resources"):
        findings.append("resource estimates unavailable")
    if len(request.get("engine", [])) > 1:
        findings.append("ambiguous engine declaration")
    if request.get("network") or request.get("backend"):
        findings.append("review connected workload and tier scope")
    plan = {
        "contract": "production-plan/v1", "intake_id": intake_id, "job": asdict(job),
        "intake": intake, "blockers": findings + ["rights and dependency closure not verified",
                                                "manufacturing not authorized"],
        "destinations": {t: _destination(t) for t in request["targets"]},
        "stages": ["identity and rights", "resolve dependencies and recipes", "prepare assets",
                   "build and package candidate", "independent QA", "fresh authorized acceptance",
                   "manifest", "Gate A", "export"],
        "criteria": ["functional regression", "security, privacy and accessibility",
                     "measured performance", "current platform profile", "reproducibility",
                     "accepted evidence for every selected output"]
        + (["gameplay and human review"] if request["product_type"] == "game" else []),
        "requires": ["AUTH-0 readiness", "AUTH-1 manufacturing", "AUTH-2 scoped execution",
                     "AUTH-3 protected resources", "AUTH-4 separately for external distribution"],
        "execution_authorized": False,
    }
    plan_id = _digest(plan)
    audit = ExecutionRecord(job_id, "intake", "planned", (
        Evidence(job_id, "source-sha256", tree), Evidence(job_id, "plan-sha256", plan_id)))
    body = {"plan": plan, "plan_sha256": plan_id, "audit": asdict(audit), "created": timestamp,
            "revision": previous["revision"] + 1 if previous else 1,
            "previous": previous["audit_sha256"] if previous else None}
    return {**body, "audit_sha256": _digest(body)}


def _history(directory):
    previous = None
    if directory.is_symlink():
        raise ValueError("unsafe record store")
    for path in sorted(directory.glob("*.json")):
        raw = path.read_bytes()
        saved = strict_json(raw)
        intake = saved["plan"]["intake"]
        request = _validate(intake["request"])
        expected = _record(request, intake["snapshot"], previous, saved["created"])
        if (request["product_id"] != directory.name
                or path.name != f"{expected['revision']:08d}.json"
                or raw != _encode(expected)):
            raise ValueError("record integrity failure")
        if previous:
            _match_identity(previous, request)
        previous = saved
        yield saved


def _match_identity(record, request):
    prior = record["plan"]["intake"]["request"]
    if any(prior[k] != request[k] for k in IDENTITY):
        raise ValueError("product identity collision")


def reconcile(store: Path, product_id: str, checkpoint: str, source: Path | None = None):
    """Require an independently retained head to detect rollback, including loss of the tail."""
    last = None
    for last in _history(store / _token(product_id)):
        pass
    if not last or last["audit_sha256"] != checkpoint:
        raise ValueError("missing or mismatched checkpoint")
    if source is not None and inspect_source(source) != last["plan"]["intake"]["snapshot"]:
        raise ValueError("source no longer matches plan")
    return last


def register(store: Path, source: Path, request: dict):
    """Store only inventory and planning evidence, outside the imported tree."""
    request = _validate(request)
    if store.resolve().is_relative_to(source.resolve()) or source.resolve().is_relative_to(store.resolve()):
        raise ValueError("source and record roots must be disjoint")
    snapshot = inspect_source(source)
    directory = store / request["product_id"]
    directory.mkdir(parents=True, exist_ok=True)
    previous = None
    for previous in _history(directory):
        _match_identity(previous, request)
        prior = previous["plan"]["intake"]
        if (request.get("source_revision") and request["source_revision"] == prior["request"].get("source_revision")
                and snapshot["files"] != prior["snapshot"]["files"]):
            raise ValueError("revision reused for changed source")
    current = _record(request, snapshot, previous, datetime.now(timezone.utc).isoformat())
    if previous and previous["plan_sha256"] == current["plan_sha256"]:
        return previous
    path = directory / f"{current['revision']:08d}.json"
    _publish(path, _encode(current), lambda: None)
    return strict_json(_encode(current))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("--source", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--request", type=Path)
    mode.add_argument("--verify", nargs=2, metavar=("PRODUCT_ID", "AUDIT_SHA256"))
    args = parser.parse_args()
    try:
        if args.request:
            if not args.source:
                parser.error("--request requires --source")
            with args.request.open("rb") as stream:
                data = stream.read(65537)
            if len(data) > 65536:
                raise ValueError("request too large")
            record = register(args.store, args.source, strict_json(data))
        else:
            record = reconcile(args.store, *args.verify, args.source)
    except (ValueError, OSError, TypeError, KeyError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(record, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
