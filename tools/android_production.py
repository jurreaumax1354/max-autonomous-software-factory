"""U04 local synthetic Android production. No install, upload or production key options."""
import argparse
from concurrent.futures import CancelledError, ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from factory.core.models import JobId
from factory.runtime import acceptance
from factory.runtime.acceptance import _encode
from factory.runtime.android_package import AndroidSDK
from factory.runtime.android_profile import OUTPUTS, PROFILE, Signing, signing_policy
from factory.runtime.execution_plan import discover
from factory.runtime.local import digest
from factory.runtime.product_intake import _digest
from factory.runtime.qualification import retain
from factory.runtime.source_snapshot import inspect_with_contents
from tools.bemax_factory_fixture import SyntheticProvider
from factory.runtime.common_source import prepare
from tools.destination_boundary import open_boundary


def job_id(pin, target):
    return JobId("synthetic-" + _digest([PROFILE, pin, target])[:32])


def branch(output, execution, target, provider, files, snapshot=None):
    plan = execution["plan"]
    info = plan["destinations"][target]
    job = job_id(execution["sha256"], target)
    root = output / job
    policy = ({"requested": Signing.UNSIGNED, "production_ready": False}
              if plan.get("profile") == "consolidated-export/v1" else signing_policy(Signing.TEST))
    status = {"job": job, "target": target, "plan": execution["sha256"],
              "signing_policy": policy, "signing": None, "installation": "NOT VERIFIED",
              "upgrade": "NOT VERIFIED", "build_executed": False, "package_validated": False,
              "export_qualified": False, "gate_a": False, "gate_b_ext": "BLOCKED",
              "artifact": None, "manifest": None, "verdict": "BLOCKED"}
    boundary = None
    try:
        boundary = open_boundary(root, execution, target, provider, set(), PROFILE)
        record, permit, finish, commit = boundary
        permit("validate-inputs", "inventory")
        record("source", digest=plan["source_sha256"], profile=PROFILE, identity=info["identity"])
        finish("validate-inputs")
        permit("prepare", "initialize")
        inputs = prepare(plan, target, files, root, record)
        if not info["recipe"] or info["blockers"]:
            raise ValueError("; ".join(info["blockers"]) or "no verified recipe")
        sdk = AndroidSDK(root, info["tool_paths"], record)
        finish("prepare")
        permit("build", "build")
        sdk.compile(inputs)
        status["build_executed"] = True
        finish("build")
        permit("package", "package")
        sdk.package(target)
        record("signing", state=Signing.UNSIGNED)
        permit("package", "package")
        if plan.get("profile") == "consolidated-export/v1":
            finish("package")
            permit("validate", "qualify")
            inventory = sdk.inspect_unsigned(target, info["identity"])
            record("unsigned_candidate", inventory=inventory, sha256=digest(root / OUTPUTS[target]))
            raise ValueError("unsigned candidate quarantined; signing not authorized")
        signing = sdk.test_sign(target)
        status["signing"] = signing
        record("signing", **signing)
        finish("package")
        permit("validate", "qualify")
        inventory = sdk.verify(target, info["identity"], signing)
        status["package_validated"] = True
        finish("validate")
        product = plan["product"]
        name = OUTPUTS[target]
        artifact = signing["signed_sha256"]
        context = {"synthetic": True, "scaffold": PROFILE, "job": job, "target": target,
                   "product": product["product_id"], "version": product["product_version"],
                   "project": product["project_id"], "identity": info["identity"], "signing": signing,
                   "source_sha256": plan["source_sha256"], "plan_sha256": execution["sha256"],
                   "recipe_sha256": _digest(info["recipe"]), "adapter_sha256": _digest(info["adapter"]),
                   "inventory": inventory, "scope": "local synthetic package checks only",
                   "device_verified": False, "store_ready": False}
        payload = _encode({**context, "sha256": {name: artifact}})
        result = {**context, "artifact": name, "artifact_sha256": artifact}

        def refresh():
            if digest(root / name) != artifact:
                raise ValueError("changed package")
            return permit("accept", "package")

        commit(payload, result, refresh)
        status.update(gate_a=True, verdict="PASS", artifact=artifact,
                      manifest=digest(root / "manifest.json"))
    except (CancelledError, ValueError, OSError, BadZipFile, ParseError, subprocess.SubprocessError) as exc:
        status["reason"] = str(exc) if isinstance(exc, (ValueError, PermissionError)) else type(exc).__name__
        if boundary:
            boundary.record("failure", error=type(exc).__name__, recovery=acceptance.reconcile(root),
                            reason=status["reason"])
    finally:
        if boundary and snapshot is not None:
            retain(root, execution, target, snapshot, files)
    return status


def run(store, product, checkpoint, source, pinned, output, providers, coordinator=ThreadPoolExecutor):
    execution = discover(store, product, checkpoint, source, android=True)
    if _encode(execution) != _encode(pinned):
        raise ValueError("execution plan mismatch")
    plan = execution["plan"]
    if plan["product"]["rights_reference"] != "fixture-only":
        raise ValueError("only synthetic rights scope permitted")
    if any(output.resolve().is_relative_to(p.resolve()) for p in (source, store)):
        raise ValueError("output overlaps trusted inputs")
    snapshot, files = inspect_with_contents(source)
    if _digest(snapshot["files"]) != plan["source_sha256"]:
        raise ValueError("changed snapshot")
    with coordinator(max_workers=2) as pool:
        futures = {t: pool.submit(branch, output, execution, t, providers.get(t), files, snapshot)
                   for t in plan["destinations"]}
        return {t: work.result() for t, work in futures.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("product")
    parser.add_argument("checkpoint")
    parser.add_argument("source", type=Path)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--synthetic", action="store_true", required=True)
    args = parser.parse_args()
    pinned = json.loads(args.plan.read_bytes())
    providers = {t: SyntheticProvider(args.output, job=job_id(pinned["sha256"], t),
                                      project=pinned["plan"]["product"]["project_id"]) for t in OUTPUTS}
    results = run(args.store, args.product, args.checkpoint, args.source, pinned, args.output, providers)
    print(json.dumps(results, indent=2, sort_keys=True))
    if any(row["verdict"] != "PASS" for row in results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
