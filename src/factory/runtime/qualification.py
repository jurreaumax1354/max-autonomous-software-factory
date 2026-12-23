"""Read-only assessment plus write-once U06 evidence. Never authorizes a stage."""
import argparse
import json
from zipfile import BadZipFile

from factory.quality.provenance import compliance, environment, supply
from factory.quality.universal import WEB, browser_checks, gates, lifecycle, performance
from factory.runtime.common_source import projected_inputs
from factory.runtime import acceptance, android_profile, ios_profile, web_package
from factory.runtime.acceptance import _encode, _hash, _publish
from factory.runtime.local import digest
from factory.runtime.product_intake import _digest
from factory.runtime.sim_distribution import strict_json
from factory.runtime.source_snapshot import inspect_source

FILE = "qualification.json"
SCHEMA = "manufacturing-evidence/v1"
WEB_FILES = dict.fromkeys(WEB, "site.zip")
ARTIFACT = {**WEB_FILES, **android_profile.OUTPUTS, ios_profile.TARGET: ios_profile.EXPORT}
CONTROL = ("audit.jsonl", "acceptance.json", "manifest.json", "report.json")


def hashes(root, target):
    records = {}
    for name in (*CONTROL, ARTIFACT[target]):
        path = root / name
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError("unsafe evidence")
        if path.exists():
            records[name] = digest(path)
    prepared = root / "prepared"
    if prepared.is_symlink():
        raise ValueError("unsafe project")
    if prepared.exists():
        records.update({"prepared/" + f["path"]: f["sha256"] for f in inspect_source(prepared)["files"]})
    return records


def signing(target, result):
    if target in WEB:
        return "NOT_APPLICABLE"
    if target == ios_profile.TARGET:
        if result["identity"]["signing"] != ios_profile.Signing.UNSIGNED:
            raise ValueError("invalid archive signing")
        return "unsigned"
    proof = result["signing"]
    android_profile.signing_policy(proof["state"])
    if proof["signed_sha256"] != result["artifact_sha256"]:
        raise ValueError("changed signed bytes")
    return proof["state"]


def accepted(root, execution, target, events, records, checks):
    plan = execution["plan"]
    product = plan["product"]
    entry = strict_json((root / "acceptance.json").read_bytes())
    result = entry["result"]
    expected = {"job": root.name, "target": target, "project": product["project_id"],
                "product": product["product_id"], "version": product["product_version"],
                "artifact": ARTIFACT[target], "artifact_sha256": records[ARTIFACT[target]]}
    if (any(result[k] != value for k, value in expected.items())
            or result.get("plan", result.get("plan_sha256")) != execution["sha256"]
            or result.get("source", result.get("source_sha256")) != plan["source_sha256"]
            or entry["authorization"]["allowed"] is not True):
        raise ValueError("acceptance scope mismatch")
    measurements = {"storage_bytes": (root / ARTIFACT[target]).stat().st_size}
    if target in WEB:
        web_package.verify_package(root / ARTIFACT[target], result["inventory"])
        browser, = [e for e in events if e["event"] == "browser"]
        proof = browser["evidence"]
        if browser["artifact"] != result["artifact_sha256"] or _digest(proof) != result["browser_sha256"]:
            raise ValueError("unbound browser result")
        measurements["startup_ms"] = browser_checks(checks, proof, target)
    checks["package_integrity"] = "LOCAL_PASS"
    return entry, signing(target, result), measurements


def assess(root, execution, target, snapshot, files):
    plan = execution["plan"]
    product = plan["product"]
    descriptor = plan["destinations"][target]
    if (_digest(plan) != execution["sha256"] or _digest(snapshot["files"]) != plan["source_sha256"]
            or {r["path"]: r["sha256"] for r in snapshot["files"]} != web_package.inventory(files)):
        raise ValueError("changed plan or source")
    records = hashes(root, target)
    events = [strict_json(line) for line in (root / "audit.jsonl").read_bytes().splitlines()]
    if not events or any(e["job"] != root.name or e["plan"] != execution["sha256"]
                         or e["target"] != target for e in events):
        raise ValueError("uncorrelated audit")
    sbom = supply(snapshot, files, product)
    if "counter.json" in files:
        files = projected_inputs(files, product, target)
        project = plan["common_source"]["projects"][target]
        projections = [e["descriptor_sha256"] for e in events if e["event"] == "projection"]
        if projections or (root / "prepared").exists() or (root / "acceptance.json").exists():
            actual = {k.removeprefix("prepared/"): v for k, v in records.items() if k.startswith("prepared/")}
            if (projections != [_digest(project)] or actual != project["inventory"]
                    or actual != web_package.inventory(files)):
                raise ValueError("unbound prepared project")
            sbom["projection"] = project
    env = environment(plan, target, sbom)
    engine = (plan["engine"]["selected"] or {}).get("family")
    checks = gates(product, engine, target)
    state = acceptance.reconcile(root)
    checkpoints = [e["task"] for e in events if e["event"] == "checkpoint"]
    actions = [e for e in events if e["event"] == "authorization"]
    failures = [e.get("error", "unknown") for e in events if e["event"] == "failure"]
    decisions = [{k: e.get(k) for k in ("task", "action", "principal", "provider_id", "allowed",
                                         "decision_id", "reason", "evidence_reference")} for e in actions]
    entry = {}
    signature = None
    observations = {}
    complete = state == "COMPLETE" and not failures
    if complete:
        try:
            entry, signature, observations = accepted(root, execution, target, events, records, checks)
        except (ValueError, KeyError, TypeError, OSError, BadZipFile, AttributeError):
            complete = False
            checks = gates(product, engine, target)
            failures.append("inconsistent qualification evidence")
    browser = next((e["evidence"] for e in events if e["event"] == "browser"), None) if complete else None
    env["browser_agents"] = sorted({v.get("agent", "unknown") for v in browser["viewports"]}) if browser else []
    artifact = records.get(ARTIFACT[target])
    completed = {t["stage"] for t in plan["tasks"] if t["target"] == target and t["id"] in checkpoints}
    milestones = lifecycle(product, checks, bool(artifact) and "package" in completed, complete)
    milestones.update(intake_verified=True, recipe_resolved=bool(descriptor.get("recipe")),
                      environment_ready="LOCAL_PASS" if complete else (
                          "BLOCKED" if env["tool_gaps"] else "NOT_VERIFIED"),
                      build_completed="build" in completed, validation_completed="validate" in completed,
                      manufactured=complete, engine_compatible="LOCAL_PASS" if complete else "NOT_VERIFIED")
    observations["asset_bytes"] = sum(asset["bytes"] for asset in sbom["assets"])
    return {"schema": SCHEMA, "synthetic": True, "job": root.name, "target": target,
            "product": {k: product.get(k) for k in ("project_id", "product_id", "product_type",
                                                    "product_version", "repository", "source_revision", "tier")},
            "source_sha256": plan["source_sha256"], "intake_checkpoint": plan["checkpoint"],
            "production_plan_sha256": plan["production_plan_sha256"], "plan_sha256": execution["sha256"],
            "environment": env, "sbom": sbom, "compliance": compliance(product, target, files),
            "quality_gates": checks, "performance": performance({}, observations), "stages": milestones,
            "signing": signature, "artifact_sha256": artifact, "manifest_sha256": records.get("manifest.json"),
            "browser": browser, "accepted_at": entry.get("accepted_at"),
            "build_events": [e for e in events if e["event"] in ("archive", "pack", "tool", "signing")],
            "evidence_sha256": records, "transaction": entry.get("transaction"), "authorization": decisions,
            "tasks": [task for task in plan["tasks"] if task["target"] in ("shared", target)],
            "checkpoints": checkpoints, "failures": failures, "cancelled": "CancelledError" in failures,
            "acceptance_state": state, "disposition": "LOCAL_ONLY" if complete else "QUARANTINE",
            "distribution": "BLOCKED", "operational": False}


def retain(root, execution, target, snapshot, files):
    record = assess(root, execution, target, snapshot, files)

    def guard():
        if hashes(root, target) != record["evidence_sha256"]:
            raise ValueError("evidence changed")

    _publish(root / FILE, _encode(record), guard)


def reconcile(root, source, expected):
    """Fail closed without an independently retained digest. Never modify committed evidence."""
    try:
        if (root / FILE).is_symlink():
            raise ValueError("unsafe record")
        raw = (root / FILE).read_bytes()
        if _hash(raw) != expected:
            raise ValueError("wrong record checkpoint")
        row = strict_json(raw)
        if (row["schema"] != SCHEMA or row["job"] != root.name or root.is_symlink()
                or row["source_sha256"] != _digest(inspect_source(source)["files"])
                or row["evidence_sha256"] != hashes(root, row["target"])
                or row["acceptance_state"] != acceptance.reconcile(root)):
            raise ValueError("changed evidence or source")
        if row["disposition"] == "LOCAL_ONLY" and row["acceptance_state"] == "COMPLETE":
            return "LOCAL_ONLY"
        return "QUARANTINE"
    except (ValueError, TypeError, KeyError, OSError, RecursionError):
        return "QUARANTINE"


if __name__ == "__main__":
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("checkpoint")
    args = parser.parse_args()
    disposition = reconcile(args.job, args.source, args.checkpoint)
    print(json.dumps({"disposition": disposition, "execution_authorized": False}))
    raise SystemExit(0 if disposition == "LOCAL_ONLY" else 1)
