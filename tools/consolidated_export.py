"""Single intake, local test authorization only. No publication or signing."""
import argparse
from concurrent.futures import CancelledError, ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
from time import monotonic_ns
from zipfile import BadZipFile

from factory.quality.universal import NATIVE, WEB
from factory.runtime import android_profile, ios_profile, product_intake, qualification
from factory.runtime import first_party_eligibility as first_party
from factory.runtime.acceptance import _encode, _hash, _publish
from factory.runtime.execution_plan import discover
from factory.runtime.local import digest
from factory.runtime.product_intake import _digest
from factory.runtime.sim_distribution import strict_json
from factory.runtime.source_snapshot import inspect_with_contents
from tools import android_production as android, ios_production as ios, web_production as web
from tools.bemax_factory_fixture import SyntheticProvider

CONTRACT = "consolidated-export/v1"
ERRORS = (ValueError, KeyError, TypeError, OSError, BadZipFile, CancelledError,
          subprocess.SubprocessError, RecursionError)


def branch_id(pin, target):
    if target in WEB:
        return web.job_id(pin, target)
    if target == ios_profile.TARGET:
        return ios.job_id(pin)
    return android.job_id(pin, target)


def _first_party_job(execution):
    return {"contract": first_party.EXPORT, "pathway": "first-party-max",
            "eligibility": first_party.decision(), "authorization_mode": "synthetic-local",
            "execution": execution, "required": ["web"], "optional": [],
            "branches": {"web": branch_id(execution["sha256"], "web")},
            "delivery_authorized": False}


def prepare(store, product, checkpoint, source, optional=(), *, eligibility=None, prior_root=None):
    if eligibility is not None:
        if optional or prior_root is None or prior_root.is_symlink():
            raise ValueError("exact required scope and prior evidence required")
        original = discover(store, product, checkpoint, source, first_party=True)
        execution = first_party.bind(eligibility, original)
        prior = _observe(prior_root, original, "web", *inspect_with_contents(source),
                         first_party.QUALIFICATION)
        if not prior["local_pass"] or prior["artifact_sha256"] != first_party.PACKAGE:
            raise ValueError("unverified prior Web qualification")
        return _first_party_job(execution)
    if prior_root is not None:
        raise ValueError("first-party eligibility required")
    execution = discover(store, product, checkpoint, source, consolidated=True)
    plan = execution["plan"]
    if product == first_party.decision()["product_id"] or plan["source_sha256"] == first_party.SOURCE:
        raise ValueError("first-party source cannot be reclassified")
    targets = set(plan["destinations"])
    if not set(optional) < targets or len(set(optional)) != len(optional):
        raise ValueError("need distinct optional targets and at least one required target")
    return {"contract": CONTRACT, "synthetic": True, "execution": execution,
            "required": sorted(targets - set(optional)), "optional": sorted(optional),
            "branches": {t: branch_id(execution["sha256"], t) for t in sorted(targets)},
            "native_planning_targets": list(NATIVE), "delivery_authorized": False}


def verdict(required, rows):
    """Local acceptance is progress, never sufficient for COMPLETE."""
    if not required or set(required) - rows.keys() or any(r.get("delivery_accepted") for r in rows.values()):
        return "REJECTED"
    states = []
    for target in required:
        row = rows[target]
        if row["status"] == "COMPLETE":
            if not (row.get("local_pass") and row.get("qualification_sha256")
                    and row.get("manifest_sha256") and row.get("artifact_sha256")
                    and row.get("transaction") and row.get("disposition") == "LOCAL_ONLY"
                    and all(row.get("stages", {}).get(k) is True for k in
                            ("destination_qualified", "runtime_smoke", "integrity_verified", "local_acceptance"))):
                return "REJECTED"
        states.append(row["status"])
    if set(states) == {"COMPLETE"}:
        return "COMPLETE"
    if any(r.get("local_pass") for r in rows.values()):
        return "PARTIAL"
    return next((s for s in ("REJECTED", "QUARANTINED", "FAILED", "BLOCKED") if s in states), "BLOCKED")


def _observe(root, execution, target, snapshot, files, pin):
    """Rebuild the U06 assessment from original evidence, never from runner success flags."""
    plan = execution["plan"]
    descriptor = plan["destinations"][target]
    job = branch_id(execution["sha256"], target)
    folder = root / job
    row = {"job": job, "target": target, "workspace": job, "adapter": descriptor["adapter"],
           "recipe": descriptor.get("recipe"), "tool_paths": descriptor.get("tool_paths"),
           "blockers": descriptor.get("blockers", []) + descriptor.get("tool_gaps", []),
           "evidence": job + "/" + qualification.FILE, "toolchain": descriptor.get("toolchain"),
           "manifest": None,
           "qualification_sha256": pin, "local_pass": False, "status": "QUARANTINED",
           "artifact": None, "manifest_sha256": None, "artifact_sha256": None,
           "delivery_accepted": False}
    try:
        path = folder / qualification.FILE
        if not pin or folder.is_symlink() or path.is_symlink() or digest(path) != pin:
            raise ValueError("missing or changed qualification")
        record = qualification.assess(folder, execution, target, snapshot, files)
        if _digest(record) != pin:
            raise ValueError("branch evidence differs from checkpoint")
        row.update({k: record[k] for k in ("stages", "transaction", "authorization", "acceptance_state",
                   "checkpoints", "failures", "signing", "quality_gates", "evidence_sha256", "disposition")})
        actions = record["authorization"]
        if not actions or any(d["allowed"] is not True for d in actions):
            row["status"] = "REJECTED"
        elif record["disposition"] == "LOCAL_ONLY":
            stages = record["stages"]
            if not all(stages[k] for k in ("local_acceptance", "manufactured", "package_generated",
                                            "integrity_verified", "validation_completed")):
                raise ValueError("incomplete stage evidence")
            if target in WEB and not stages["runtime_smoke"]:
                raise ValueError("missing browser smoke")
            if target == "web+pwa" and not stages["update_recovery"]:
                raise ValueError("missing update evidence")
            manifest = strict_json((folder / "manifest.json").read_bytes())
            row.update(local_pass=True, status="PARTIAL", artifact=qualification.ARTIFACT[target],
                       manifest=job + "/manifest.json",
                       inventory=manifest["inventory"], manifest_sha256=record["manifest_sha256"],
                       artifact_sha256=record["artifact_sha256"])
            if (stages["destination_qualified"] and stages["runtime_smoke"]
                    and (plan["product"]["product_type"] != "game" or stages["playability"] is True)):
                row["status"] = "COMPLETE"
        elif record["acceptance_state"] == "UNACCEPTED" and not record["artifact_sha256"]:
            row["status"] = "FAILED" if descriptor.get("recipe") and not descriptor.get("tool_gaps") else "BLOCKED"
    except ERRORS as exc:
        row["fault"] = type(exc).__name__
    return row


def summarize(root, job, pins, snapshot, files):
    execution = job["execution"]
    plan = execution["plan"]
    rows = {t: _observe(root, execution, t, snapshot, files, pins.get(t)) for t in job["branches"]}
    for target, row in rows.items():
        row["required"] = target in job["required"]
    route = {"contract": CONTRACT, "synthetic": True}
    if job["contract"] == first_party.EXPORT:
        route = {k: job[k] for k in ("contract", "pathway", "authorization_mode", "eligibility")}
        route.update(eligibility_sha256=plan["eligibility_sha256"], u02_sha256=plan["u02_sha256"])
        if rows["web"]["local_pass"] and rows["web"]["artifact_sha256"] != first_party.PACKAGE:
            raise ValueError("unexpected first-party artifact")
    return {**route, "job_sha256": _digest(job),
            "product": plan["product"]["product_id"], "version": plan["product"]["product_version"],
            "repository": plan["product"]["repository"], "intake_id": plan["intake_id"],
            "checkpoint": plan["checkpoint"], "source_sha256": plan["source_sha256"],
            "production_plan_sha256": plan["production_plan_sha256"], "execution_sha256": execution["sha256"],
            "required": job["required"], "optional": job["optional"], "branches": rows,
            "verdict": verdict(job["required"], rows), "delivery_accepted": False, "gate_b_ext": "BLOCKED"}


def _snapshot(store, source, job):
    plan = job["execution"]["plan"]
    record = product_intake.reconcile(store, plan["product"]["product_id"], plan["checkpoint"])
    snapshot, files = inspect_with_contents(source)
    if (snapshot != record["plan"]["intake"]["snapshot"] or record["plan_sha256"] != plan["production_plan_sha256"]
            or _digest(snapshot["files"]) != plan["source_sha256"]):
        raise ValueError("changed source or intake")
    return snapshot, files


def run(store, source, root, job, providers, *, optional=(), coordinator=ThreadPoolExecutor,
        eligibility=None, prior_root=None):
    """Operator scope is separate from supplied plan bytes. One exclusive attempt root."""
    plan = job["execution"]["plan"]

    def resolve():
        return prepare(store, plan["product"]["product_id"], plan["checkpoint"], source, optional,
                       eligibility=eligibility, prior_root=prior_root)

    expected = resolve()
    if eligibility is not None and any(type(p) is not SyntheticProvider for p in providers.values()):
        raise ValueError("local test provider only")
    if _encode(expected) != _encode(job) or set(providers) - job["branches"].keys():
        raise ValueError("plan or selection mismatch")
    if any(root.resolve().is_relative_to(p.resolve()) for p in (source, store)):
        raise ValueError("output overlaps input")
    job = expected
    snapshot, files = _snapshot(store, source, job)
    execution = job["execution"]
    if root.exists():
        raise FileExistsError(root)
    # One durable claim per execution digest within the trusted intake store,
    # including across different output paths. Never retry an uncertain attempt.
    claim = store / (".u07-" + execution["sha256"])
    _publish(claim, _encode({"job_sha256": _digest(job)}), lambda: None)
    root.mkdir(mode=0o700)
    _publish(root / "job.json", _encode(job), lambda: None)
    done = set()

    def revalidate():
        if (_encode(resolve()) != _encode(job) or digest(root / "job.json") != _digest(job)
                or digest(root / job["branches"]["web"] / "site.zip") != first_party.PACKAGE):
            raise ValueError("first-party binding changed before acceptance")

    def dispatch(target, base=None):
        started = monotonic_ns()
        provider = providers.get(target)
        candidate = fault = pin = None
        try:
            inputs = files.copy()
            if target in WEB:
                if target == "web+pwa" and base is None:
                    raise ValueError("Web prerequisite unavailable")
                candidate = web.branch(root, execution, target, provider, inputs, done, coordinator,
                                       base, snapshot=snapshot,
                                       revalidate=revalidate if eligibility is not None else None)
            elif target == ios_profile.TARGET:
                ios.branch(root, execution, provider, inputs, snapshot, coordinator)
            else:
                android.branch(root, execution, target, provider, inputs, snapshot)
        except Exception as exc:
            # Isolate worker errors. Only durable evidence can establish acceptance.
            fault = type(exc).__name__
        folder = root / job["branches"][target]
        path = folder / qualification.FILE
        try:
            if not folder.is_symlink() and not path.is_symlink() and path.is_file():
                pin = digest(path)
        except OSError as exc:
            fault = type(exc).__name__
        return candidate, pin, {"job": folder.name, "start_ns": started,
                                "end_ns": monotonic_ns(), "error": fault}

    pins, intervals = {}, {}
    # Browser and its completed task set are exclusive to the Web → PWA chain.
    with coordinator(max_workers=4) as pool:
        futures = {t: pool.submit(dispatch, t) for t in job["branches"] if t != "web+pwa"}
        if "web" in futures:
            candidate, pins["web"], intervals["web"] = futures.pop("web").result()
            if "web+pwa" in job["branches"]:
                base = None
                if candidate is not None and _observe(
                        root, execution, "web", snapshot, files, pins["web"])["local_pass"]:
                    base = candidate
                futures["web+pwa"] = pool.submit(dispatch, "web+pwa", base)
        for target, future in futures.items():
            _, pins[target], intervals[target] = future.result()

    # Observability only: timings are not inputs to deterministic verdicts.
    _publish(root / "coordination.json", _encode({"contract": "branch-times/v1",
             "job_sha256": _digest(job), "intervals": intervals}), lambda: None)
    snapshot, files = _snapshot(store, source, job)
    result = summarize(root, job, pins, snapshot, files)

    def guard():
        if digest(root / "job.json") != _digest(job) or summarize(root, job, pins, *_snapshot(store, source, job)) != result:
            raise ValueError("evidence changed before index commit")

    _publish(root / "index.json", _encode(result), guard)
    return result


def reconcile(store, source, root, checkpoint):
    """Read only. A changed branch loses its verdict; never mint a new acceptance."""
    if (root / "index.json").is_symlink() or (root / "job.json").is_symlink():
        raise ValueError("unsafe consolidated records")
    raw = (root / "index.json").read_bytes()
    if _hash(raw) != checkpoint or root.is_symlink():
        raise ValueError("untrusted consolidated index")
    prior = strict_json(raw)
    job = strict_json((root / "job.json").read_bytes())
    if prior["job_sha256"] != _digest(job) or job["contract"] not in (CONTRACT, first_party.EXPORT):
        raise ValueError("untrusted consolidated job")
    if job["contract"] == first_party.EXPORT:
        execution = job["execution"]
        plan = execution["plan"].copy()
        for key in ("export_contract", "u02_sha256", "eligibility_sha256"):
            plan.pop(key)
        original = {"plan": plan, "sha256": _digest(plan), "audit": execution["u02_audit"]}
        expected = _first_party_job(first_party.bind(job["eligibility"], original))
        if _encode(expected) != _encode(job):
            raise ValueError("inconsistent first-party binding")
    claim = store / (".u07-" + job["execution"]["sha256"])
    if claim.is_symlink() or claim.read_bytes() != _encode({"job_sha256": _digest(job)}):
        raise ValueError("unmatched execution claim")
    pins = {t: row["qualification_sha256"] for t, row in prior["branches"].items()}
    current = summarize(root, job, pins, *_snapshot(store, source, job))
    if (prior["verdict"] != verdict(job["required"], prior["branches"])
            or prior["delivery_accepted"] is not False or prior["required"] != job["required"]):
        raise ValueError("invalid prior verdict")
    if current != prior and all(row.get("fault") is None for row in current["branches"].values()):
        raise ValueError("inconsistent consolidated verdict")
    return current


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--synthetic-request", type=Path)
    mode.add_argument("--verify", metavar="INDEX_SHA256")
    parser.add_argument("--optional", action="append", default=[])
    args = parser.parse_args()
    if args.verify:
        result = reconcile(args.store, args.source, args.output, args.verify)
    else:
        request = strict_json(args.synthetic_request.read_bytes())
        if request.get("rights_reference") != "fixture-only":
            parser.error("synthetic fixture required")
        intake = product_intake.register(args.store, args.source, request)
        job = prepare(args.store, request["product_id"], intake["audit_sha256"], args.source, args.optional)
        providers = {t: SyntheticProvider(args.output, job=j, project=request["project_id"])
                     for t, j in job["branches"].items()}
        result = run(args.store, args.source, args.output, job, providers, optional=args.optional)
    print(json.dumps(result, indent=2, sort_keys=True))
    print("Result digest:", _digest(result))
    raise SystemExit(0 if result["verdict"] == "COMPLETE" else 1)


if __name__ == "__main__":
    main()
