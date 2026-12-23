"""U03 offline synthetic execution only. No external dispatch or credentials."""

import argparse
from base64 import b64encode
from concurrent.futures import CancelledError, ThreadPoolExecutor
import json
from pathlib import Path
import resource
import subprocess
import sys
from time import monotonic_ns
from zipfile import BadZipFile

from factory.core.models import JobId
from factory.runtime import acceptance, first_party_web, first_party_pwa
from factory.quality.universal import browser_checks
from factory.runtime.acceptance import _encode
from factory.runtime.execution_plan import discover
from factory.runtime.local import digest
from factory.runtime.product_intake import _digest
from factory.runtime.qualification import retain
from factory.runtime.source_snapshot import inspect_with_contents
from factory.runtime.web_package import PROFILE, inventory, pwa_files, verify_package, web_files
from tools.bemax_factory_fixture import SyntheticProvider
from tools.web_browser import chromium
from factory.runtime.common_source import prepare
from tools.destination_boundary import open_boundary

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


def branch(output, execution, target, provider, source, done, coordinator, base=None, *,
           snapshot=None, revalidate=None):
    plan = execution["plan"]
    pin = execution["sha256"]
    job = job_id(pin, target)
    root = output / job
    product = plan["product"]
    info = plan["destinations"][target]
    pwa = plan.get("profile") == first_party_pwa.PROFILE
    native = pwa or plan.get("profile") == first_party_web.PROFILE
    if native and (target != (first_party_pwa.TARGET if pwa else "web") or _digest(plan) != pin or product != first_party_web.REQUEST
                   or revalidate is None):
        raise ValueError("invalid first-party plan")
    if not native and (not info["recipe"] or info["recipe"]["engine"] != "static-web"):
        raise ValueError("no resolved static recipe")
    original = source
    profile = plan["profile"] if native else PROFILE
    record, permit, finish, commit = open_boundary(root, execution, target, provider, done, profile)
    try:
        if native or target == "web":
            permit("validate-inputs", "inventory")
            finish("validate-inputs")
        permit("prepare", "initialize")
        source = prepare(plan, target, source, root, record)
        finish("prepare")
        permit("build", "build")
        name = product["product_name"]
        if target == "web":
            # Independent checks on the same immutable, bounded in-memory snapshot.
            with coordinator(max_workers=2) as pool:
                hashes = pool.submit(inventory, source)
                rendered = (pool.submit(first_party_web.manufacture, source, plan) if native
                            else pool.submit(web_files, source, name))
                files = rendered.result()
                record("parallel", checks=["inventory", "render"], inputs=hashes.result())
        else:
            files = first_party_pwa.manufacture(base) if pwa else pwa_files(base, name, source)
        finish("build")
        permit("package", "package")
        hashes = inventory(files)
        candidate = package(root, files, record)
        artifact = digest(root / "site.zip")
        if pwa and artifact != plan["expected_artifact_sha256"]:
            raise ValueError("unexpected PWA artifact")
        finish("package")
        permit("validate", "qualify")
        if native:
            from tools.proof_world_browser import qualify
            evidence = qualify(candidate, root)
            browser_checks({}, evidence, target)
        else:
            evidence = chromium(candidate)
        record("browser", artifact=artifact, evidence=evidence)
        finish("validate")
        context = {"job": job, "project": product["project_id"], "product": product["product_id"],
                   "version": product["product_version"], "scaffold": profile, "target": target,
                   "plan": pin, "source": plan["source_sha256"], "inventory": hashes,
                   "recipe": info["recipe"]["version"], "recipe_sha256": _digest(info["recipe"]),
                   "adapter_sha256": _digest(info["adapter"]), "synthetic": True}
        if native:
            context.update(intake=plan["intake_id"], production_plan=plan["production_plan_sha256"],
                           reference_sha256=first_party_web.REFERENCE, product_origin="first-party",
                           authorization_mode="synthetic-local", browser_sha256=_digest(evidence))
        if pwa:
            context.update(eligibility_sha256=plan["eligibility_sha256"],
                           parent_index_sha256=plan["parent_index_sha256"])
        payload = _encode({**context, "sha256": {"site.zip": artifact}})
        result = {**context, "artifact": "site.zip", "artifact_sha256": artifact,
                  "browser_sha256": _digest(evidence)}

        def refresh():
            if native:
                revalidate()
            verify_package(root / "site.zip", hashes)
            return permit("accept", "package")

        commit(payload, result, refresh)
        return candidate
    except Exception as exc:
        record("failure", error=type(exc).__name__, recovery=acceptance.reconcile(root))
        raise
    finally:
        if snapshot is not None:
            retain(root, execution, target, snapshot, original)

def run(store, product, checkpoint, source, pinned, output, providers, coordinator=ThreadPoolExecutor,
        *, first_party=False):
    """Factory owns the verified graph; the replaceable host receives eligible branches."""
    execution = discover(store, product, checkpoint, source, chromium=not first_party, first_party=first_party)
    plan = execution["plan"]
    if _encode(execution) != _encode(pinned):
        raise ValueError("execution plan mismatch")
    if first_party:
        if plan["profile"] != first_party_web.PROFILE or set(plan["destinations"]) != {"web"}:
            raise ValueError("invalid Web scope")
    elif plan["product"]["rights_reference"] != "fixture-only" or set(plan["destinations"]) - {"web", "web+pwa"}:
        raise ValueError("synthetic Web targets only")
    if output.resolve().is_relative_to(source.resolve()) or output.resolve().is_relative_to(store.resolve()):
        raise ValueError("workspace must be separate")

    def check_inputs():
        current = discover(store, product, checkpoint, source, first_party=True)
        if _encode(current) != _encode(execution):
            raise ValueError("changed first-party inputs")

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
            candidate = branch(output, execution, target, providers.get(target), files, done,
                               coordinator, base, snapshot=snapshot,
                               revalidate=check_inputs if first_party else None)
            if acceptance.reconcile(output / job) != "COMPLETE":
                raise ValueError("unconfirmed result")
            if target == "web":
                base = candidate
            results[target] = {"job": job, "verdict": "PASS", "artifact": digest(output/job/"site.zip"),
                               "manifest": digest(output/job/"manifest.json")}
        except (CancelledError, ValueError, OSError, subprocess.SubprocessError, BadZipFile) as exc:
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
