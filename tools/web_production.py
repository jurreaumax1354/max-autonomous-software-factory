"""U03 offline synthetic execution only. No external dispatch or credentials."""

import argparse
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
from time import monotonic_ns
from zipfile import BadZipFile

from factory.core.models import JobId
from factory.delivery.contracts import Gate
from factory.runtime import acceptance
from factory.runtime.acceptance import _encode, _hash, _publish
from factory.runtime.authorization import AuthorizationRequest, check_provider
from factory.runtime.execution_plan import discover
from factory.runtime.local import PRINCIPALS, digest
from factory.runtime.product_intake import _digest
from factory.runtime.source_snapshot import inspect_with_contents
from factory.runtime.web_package import PROFILE, inventory, pwa_files, verify_package, web_files
from tools.bemax_factory_fixture import SyntheticProvider
from tools.web_browser import chromium

# The child has no product directory on its import path. Inputs are data only.
PACK = """
import base64, json, resource, sys
resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
resource.setrlimit(resource.RLIMIT_AS, (256 << 20, 256 << 20))
resource.setrlimit(resource.RLIMIT_FSIZE, (24 << 20, 24 << 20))
sys.path.insert(0, sys.argv[1])
from factory.runtime.web_package import pack
files = {k: base64.b64decode(v, validate=True) for k, v in json.load(sys.stdin).items()}
with open("site.zip", "xb") as stream:
    stream.write(pack(files))
print(len(files), "files")
"""


def package(root, files, record):
    started = monotonic_ns()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    result = subprocess.run([sys.executable, "-I", "-B", "-S", "-c", PACK,
                             str(Path(__file__).resolve().parents[1] / "src")],
                            cwd=root, env={}, timeout=10, capture_output=True,
                            input=_encode({k: b64encode(v).decode() for k, v in files.items()}))
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    record("pack", exit=result.returncode, stdout=result.stdout.decode()[:256],
           stderr=result.stderr.decode(errors="replace")[:512], elapsed_ns=monotonic_ns()-started,
           child_cpu_seconds=usage.ru_utime-before.ru_utime, address_limit_mib=256)
    result.check_returncode()
    return verify_package(root / "site.zip", inventory(files))


def job_id(pin, target):
    return JobId("synthetic-" + _digest([PROFILE, pin, target])[:32])


def branch(output, execution, target, provider, source, done, coordinator, base=None):
    plan = execution["plan"]
    pin = execution["sha256"]
    job = job_id(pin, target)
    root = output / job
    product = plan["product"]
    tasks = {t["stage"]: t for t in plan["tasks"] if t["target"] in ("shared", target)}
    info = plan["destinations"][target]
    if not info["recipe"] or info["recipe"]["engine"] != "static-web":
        raise ValueError("no resolved static recipe")
    if type(provider) is not SyntheticProvider:
        raise PermissionError("explicit synthetic provider required")
    fence = provider.acceptance_fence
    generation = fence.generation
    root.mkdir(mode=0o700)
    audit = root / "audit.jsonl"
    head = sha256()
    used = set()

    def record(event, **fields):
        line = _encode(dict(event=event, job=job, plan=pin, target=target, **fields)) + b"\n"
        with audit.open("ab") as stream:
            stream.write(line)
            stream.flush()
            os.fsync(stream.fileno())
        head.update(line)

    def guard():
        if fence.generation != generation or digest(audit) != head.hexdigest():
            raise ValueError("authority or audit changed")

    def permit(stage, action):
        task = tasks[stage]
        if not set(task["depends_on"]) <= done:
            raise ValueError("dependency not satisfied")
        principal = PRINCIPALS[action]
        request = AuthorizationRequest(job, product["project_id"], principal, principal, action, str(root))

        class Capture:
            def decide(self, query):
                self.response = provider.decide(query)
                return self.response

        capture = Capture()
        check = check_provider(capture, "synthetic-factory-provider", request)
        fields = asdict(check)
        record("authorization", action=action, task=task["id"], principal=principal,
               resource=str(root), **fields)
        if not check.allowed or check.decision_id in used:
            raise PermissionError(check.reason)
        used.add(check.decision_id)
        guard()
        return fields, capture.response.expires_at, guard

    def finish(stage):
        done.add(tasks[stage]["id"])
        record("checkpoint", task=tasks[stage]["id"])

    try:
        if target == "web":
            permit("validate-inputs", "inventory")
            finish("validate-inputs")
        permit("prepare", "initialize")
        finish("prepare")
        permit("build", "build")
        name = product["product_name"]
        if target == "web":
            # Independent checks on the same immutable, bounded in-memory snapshot.
            with coordinator(max_workers=2) as pool:
                hashes = pool.submit(inventory, source)
                rendered = pool.submit(web_files, source, name)
                files = rendered.result()
                record("parallel", checks=["inventory", "render"], inputs=hashes.result())
        else:
            files = pwa_files(base, name, source)
        finish("build")
        permit("package", "package")
        hashes = inventory(files)
        candidate = package(root, files, record)
        artifact = digest(root / "site.zip")
        finish("package")
        permit("validate", "qualify")
        evidence = chromium(candidate)
        record("browser", artifact=artifact, evidence=evidence)
        finish("validate")
        context = {"job": job, "project": product["project_id"], "product": product["product_id"],
                   "version": product["product_version"], "scaffold": PROFILE, "target": target,
                   "plan": pin, "source": plan["source_sha256"], "inventory": hashes,
                   "recipe": info["recipe"]["version"], "recipe_sha256": _digest(info["recipe"]),
                   "adapter_sha256": _digest(info["adapter"]), "synthetic": True}
        payload = _encode({**context, "sha256": {"site.zip": artifact}})
        result = {**context, "artifact": "site.zip", "artifact_sha256": artifact,
                  "browser_sha256": _digest(evidence)}

        def refresh():
            verify_package(root / "site.zip", hashes)
            return permit("accept", "package")

        tx = acceptance.accept(root, payload, result, fence, generation, refresh, record)
        done.add(tasks["accept"]["id"])
        permit("manifest", "complete")
        if acceptance.reconcile(root) != "MANIFEST_COMMITTED":
            raise ValueError("acceptance incomplete")
        guard()
        record("gate", gate=Gate.PRODUCT_COMPLETE.value, transaction=tx, approved=True,
               scope=PROFILE, manifest_sha256=_hash(payload))
        report = dict(job=job, gate_a=True, local_delivery_ready=True, audit_sha256=head.hexdigest(),
                      gate_b_ext="BLOCKED", gate_b_sim="NOT_EVALUATED", synthetic=True)
        _publish(root / "report.json", _encode(report), guard)
        if acceptance.reconcile(root) != "COMPLETE":
            raise ValueError("inconsistent delivery")
        return candidate
    except Exception as exc:
        record("failure", error=type(exc).__name__, recovery=acceptance.reconcile(root))
        raise

def run(store, product, checkpoint, source, pinned, output, providers, coordinator=ThreadPoolExecutor):
    """Factory owns the verified graph; the replaceable host receives eligible branches."""
    execution = discover(store, product, checkpoint, source, chromium=True)
    plan = execution["plan"]
    if _encode(execution) != _encode(pinned):
        raise ValueError("execution plan mismatch")
    if plan["product"]["rights_reference"] != "fixture-only" or set(plan["destinations"]) - {"web", "web+pwa"}:
        raise ValueError("synthetic Web targets only")
    if output.resolve().is_relative_to(source.resolve()) or output.resolve().is_relative_to(store.resolve()):
        raise ValueError("workspace must be separate")
    snapshot, files = inspect_with_contents(source)
    if _digest(snapshot["files"]) != plan["source_sha256"]:
        raise ValueError("changed snapshot")
    done = set()
    results = {}
    base = None
    for target in ("web", "web+pwa"):
        if target not in plan["destinations"]:
            continue
        job = job_id(execution["sha256"], target)
        try:
            if target == "web+pwa" and base is None:
                raise ValueError("Web prerequisite incomplete")
            candidate = branch(output, execution, target, providers.get(target), files, done, coordinator, base)
            if acceptance.reconcile(output / job) != "COMPLETE":
                raise ValueError("unconfirmed result")
            if target == "web":
                base = candidate
            results[target] = {"job": job, "verdict": "PASS", "artifact": digest(output/job/"site.zip"),
                               "manifest": digest(output/job/"manifest.json")}
        except (ValueError, OSError, subprocess.SubprocessError, BadZipFile) as exc:
            results[target] = {"job": job, "verdict": "BLOCKED", "reason": str(exc)[:300]}
    return results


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
    providers = {target: SyntheticProvider(args.output, job=job_id(pinned["sha256"], target),
                                           project=pinned["plan"]["product"]["project_id"])
                 for target in ("web", "web+pwa")}
    results = run(args.store, args.product, args.checkpoint, args.source, pinned, args.output, providers)
    print(json.dumps(results, indent=2))
    if any(row["verdict"] != "PASS" for row in results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
