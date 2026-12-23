"""U05 synthetic unsigned archive branch; never installs or distributes."""
import argparse
from concurrent.futures import CancelledError, ThreadPoolExecutor
import json
from pathlib import Path
import plistlib
import subprocess
from zipfile import BadZipFile

from factory.core.models import JobId
from factory.runtime import acceptance, ios_archive as sdk
from factory.runtime.acceptance import _encode
from factory.runtime.execution_plan import discover
from factory.runtime.ios_profile import EXPORT, PROFILE, TARGET, inspect_icon, metadata
from factory.runtime.local import digest
from factory.runtime.product_intake import _digest
from factory.runtime.qualification import retain
from factory.runtime.source_snapshot import inspect_with_contents
from tools.bemax_factory_fixture import SyntheticProvider
from factory.runtime.common_source import prepare, projected_inputs
from tools.destination_boundary import open_boundary


def job_id(pin):
    return JobId("synthetic-" + _digest([PROFILE, pin, TARGET])[:32])


def run(store, product, checkpoint, source, pinned, output, provider, coordinator=ThreadPoolExecutor):
    execution = discover(store, product, checkpoint, source, ios=True)
    if _encode(execution) != _encode(pinned):
        raise ValueError("execution plan mismatch")
    if any(output.resolve().is_relative_to(p.resolve()) for p in (source, store)):
        raise ValueError("output overlaps input")
    plan = execution["plan"]
    snapshot, files = inspect_with_contents(source)
    if _digest(snapshot["files"]) != plan["source_sha256"]:
        raise ValueError("source changed")
    return branch(output, execution, provider, files, snapshot, coordinator)


def branch(output, execution, provider, files, snapshot, coordinator=ThreadPoolExecutor):
    plan = execution["plan"]
    product = plan["product"]["product_id"]
    profile = plan["destinations"][TARGET]
    job = job_id(execution["sha256"])
    root = output / job
    record, permit, finish, commit = open_boundary(root, execution, TARGET, provider, set(), PROFILE)
    status = {**profile, "plan": execution["sha256"], "job": job, "target": TARGET, "synthetic": True, "verdict": "BLOCKED",
              "signing": None, "signing_policy": "unsigned only", "archive_generated": False,
              "export_validated": False, "artifact": None, "manifest": None, "gate_a": False,
              "destination_qualified": False, "gate_b_ext": "BLOCKED", "simulator": "NOT VERIFIED",
              "device": "NOT VERIFIED", "distribution_export": "BLOCKED"}
    try:
        permit("validate-inputs", "inventory")
        record("profile", source=plan["source_sha256"], **profile)
        if profile["blockers"]:
            raise ValueError("; ".join(profile["blockers"]))
        request = plan["product"]
        inputs = projected_inputs(files, request, TARGET)
        with coordinator(max_workers=2) as pool:
            icon = pool.submit(inspect_icon, inputs["icon.png"])
            config = pool.submit(metadata, inputs, request["product_version"])
            identity, icon_hash = config.result(), icon.result()
        status.update(metadata=identity, icon_sha256=icon_hash)
        record("inventory", metadata=identity, icon_sha256=icon_hash)
        finish("validate-inputs")
        permit("prepare", "initialize")
        inputs = prepare(plan, TARGET, files, root, record)
        if profile["tool_gaps"]:
            raise ValueError("; ".join(profile["tool_gaps"]))
        sdk.prepare(root, inputs, profile["recipe"], identity)
        finish("prepare")
        permit("build", "build")
        binary = sdk.archive(root, identity, record)
        status.update(archive_generated=True, signing="unsigned")
        finish("build")
        permit("package", "package")
        inventory = sdk.inspect(root, identity, binary)
        sdk.export(root, inventory)
        finish("package")
        permit("validate", "qualify")
        artifact = sdk.verify_export(root, inventory)
        status["export_validated"] = True
        finish("validate")
        context = {"synthetic": True, "scaffold": PROFILE, "job": job, "target": TARGET,
                   "product": product, "version": request["product_version"], "project": request["project_id"],
                   "plan": execution["sha256"], "source_sha256": plan["source_sha256"], "profile": profile, "identity": identity,
                   "inventory": inventory, "icon_sha256": icon_hash, "distribution_ready": False,
                   "scope": "local unsigned archive only"}
        payload = _encode({**context, "sha256": {EXPORT: artifact}})
        result = {**context, "artifact": EXPORT, "artifact_sha256": artifact}
        commit(payload, result, lambda: permit("accept", "package"))
        status.update(verdict="LOCAL_ARCHIVE_ONLY", artifact=artifact, gate_a=True,
                      manifest=digest(root / "manifest.json"))
    except (CancelledError, ValueError, OSError, subprocess.SubprocessError, BadZipFile, plistlib.InvalidFileException) as exc:
        status["reason"] = str(exc) if isinstance(exc, (ValueError, PermissionError)) else type(exc).__name__
        status["recovery"] = acceptance.reconcile(root)
        record("failure", reason=status["reason"], recovery=status["recovery"])
    finally:
        retain(root, execution, TARGET, snapshot, files)
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("product")
    parser.add_argument("checkpoint")
    parser.add_argument("source", type=Path)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--synthetic", required=True, action="store_true")
    args = parser.parse_args()
    pin = json.loads(args.plan.read_bytes())
    provider = SyntheticProvider(args.output, job=job_id(pin["sha256"]),
                                 project=pin["plan"]["product"]["project_id"])
    result = run(args.store, args.product, args.checkpoint, args.source, pin, args.output, provider)
    print(json.dumps(result, indent=2, sort_keys=True))
    if not result["gate_a"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
