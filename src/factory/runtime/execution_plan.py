"""Read-only U01 -> U02 planning. No scheduling or acceptance API."""

import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path

from factory.core.models import JobId
from factory.intelligence.contracts import Evidence
from factory.quality.contracts import ExecutionRecord
from factory.runtime.engines import detect
from factory.runtime.product_intake import _digest, reconcile
from factory.runtime import android_profile, production_catalog as registry_api
from factory.runtime.source_snapshot import inspect_with_contents
from factory.runtime.toolchains import probe


def _tasks(context, targets):
    """Produce a topological order. Only explicit edges imply sequencing."""
    tasks = []

    def add(branch, stage, inputs, output):
        task_id = f"{context}/{branch}/{stage}"
        tasks.append({"id": task_id, "stage": stage, "target": branch, "depends_on": inputs,
                      "workspace": f"{context}/{branch}", "output": output,
                      "authorization": "fresh job, assignment, action and workspace check",
                      "dispatchable": False})
        return task_id

    shared = add("shared", "validate-inputs", [], "immutable dependency inventory")
    web_package = None
    for target in sorted(targets):
        inputs = [shared]
        if target == "web+pwa":
            inputs.append(web_package)
        prepare = add(target, "prepare", inputs, "isolated configuration")
        build = add(target, "build", [prepare], "candidate bytes")
        package = add(target, "package", [build], targets[target]["output"])
        if target == "web":
            web_package = package
        verify = add(target, "validate", [package], "independent QA evidence")
        commit = add(target, "accept", [verify], "fresh authorized commit")
        add(target, "manifest", [commit], "delivery manifest and Gate A evidence")
    return tasks


def _combined(request, snapshot, files, engine, host, registry):
    """Resolve only selected profiles. Keep the full request in the enclosing plan."""
    from factory.runtime import ios_profile
    from factory.quality.universal import WEB

    targets = set(request["targets"])
    if request["rights_reference"] != "fixture-only" or targets - (WEB | android_profile.OUTPUTS.keys() | {ios_profile.TARGET}):
        raise ValueError("unsupported consolidated scope")
    from factory.runtime.common_source import projected_inputs, specification
    from factory.runtime.source_snapshot import _describe

    counter = specification(files, request) if "counter.json" in files else None

    def projection(target):
        if not counter:
            return snapshot, files, engine
        inputs = projected_inputs(files, request, target)
        view = _describe(inputs)
        return view, inputs, detect(view, inputs, [])

    branches = {t: registry_api.resolve(registry, projection(t)[2], t, host, chromium=True)
                for t in sorted(targets & WEB)}
    android = sorted(targets & android_profile.OUTPUTS.keys())
    if android:
        narrow = dict(request, targets=android)
        if counter:
            narrow.pop("engine", None)
        branches.update(android_profile.resolve_android(narrow, *projection(android[0]), host, unsigned=bool(counter)))
        # Only the reviewed projection may compile to a quarantined unsigned candidate.
        for target in android:
            branch = branches[target]
            if not counter:
                branch["blockers"].append("U07 signing not authorized")
                branch["recipe"] = None
    if ios_profile.TARGET in targets:
        apple = dict(request, targets=[ios_profile.TARGET])
        branches.update(ios_profile.resolve(apple, *projection(ios_profile.TARGET), host,
                                            counter_label=counter["label"] if counter else None))
    return branches, _digest([registry_api.CHROMIUM_PIN, android_profile.PIN, ios_profile.PIN])


def discover(store: Path, product_id: str, checkpoint: str, source: Path, *,
             chromium=False, android=False, ios=False, consolidated=False, first_party=False):
    if first_party:
        if chromium or android or ios or consolidated:
            raise ValueError("conflicting planning profiles")
        chromium = True
    record = reconcile(store, product_id, checkpoint)
    plan = record["plan"]
    intake = plan["intake"]
    snapshot, files = inspect_with_contents(source)
    if snapshot != intake["snapshot"]:
        raise ValueError("source differs from pinned intake")
    request = intake["request"]
    engine = detect(snapshot, files, request.get("engine", []))
    registry = registry_api.catalog(chromium=True) if chromium or consolidated else registry_api.catalog()
    host = probe()
    if chromium or consolidated:
        present = os.access("/usr/local/bin/coderabbit-agent-browser", os.X_OK)
        host["tools"]["shared-chromium-cli"] = {"status": "READY" if present else "MISSING"}
    if sum((ios, android, chromium, consolidated)) > 1:
        raise ValueError("conflicting planning profiles")
    if consolidated:
        branches, pin = _combined(request, snapshot, files, engine, host, registry)
    elif ios:
        from factory.runtime import ios_profile
        branches = ios_profile.resolve(request, snapshot, files, engine, host)
        pin = ios_profile.PIN
    elif android:
        branches = android_profile.resolve_android(request, snapshot, files, engine, host)
        pin = android_profile.PIN
    else:
        branches = {target: registry_api.resolve(registry, engine, target, host, chromium=chromium)
                    for target in request["targets"]}
        pin = registry_api.CHROMIUM_PIN if chromium else registry_api.PIN
    if first_party:
        from factory.runtime import first_party_web
        if set(branches) != {"web"}:
            raise ValueError("first-party Web only")
        branches["web"] = first_party_web.resolve(request, files, branches["web"])
        pin = _digest([pin, branches["web"]])
    body = {
        "contract": "execution-plan/v1", "production_plan_sha256": record["plan_sha256"],
        "checkpoint": checkpoint, "job": plan["job"], "product": request,
        "source_sha256": intake["source_sha256"], "catalog_sha256": pin,
        "engine": engine, "host": host, "destinations": branches,
        "dependencies": snapshot["dependencies"], "manifests": snapshot["manifests"],
        "limits": registry_api.LIMITS, "requires": plan["requires"], "criteria": plan["criteria"],
        "blockers": plan["blockers"], "execution_authorized": False,
        "recovery": "isolate failed branch and dependents; reconcile and reauthorize a new attempt",
    }
    if first_party:
        body.update(profile=first_party_web.PROFILE, intake_id=plan["intake_id"])
    if consolidated:
        body["intake_id"] = plan["intake_id"]
        body["profile"] = "consolidated-export/v1"
        from factory.runtime.common_source import describe
        body["common_source"] = describe(body, files)
    body["tasks"] = _tasks(_digest(body), plan["destinations"])
    digest = _digest(body)
    job = JobId(plan["job"]["id"])
    audit = ExecutionRecord(job, "discovery", "planned-only", (
        Evidence(job, "intake-checkpoint", checkpoint), Evidence(job, "execution-plan-sha256", digest)))
    return {"plan": body, "sha256": digest, "audit": asdict(audit)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("product")
    parser.add_argument("checkpoint")
    parser.add_argument("source", type=Path)
    parser.add_argument("--ios", action="store_true")
    parser.add_argument("--android", action="store_true")
    parser.add_argument("--chromium", action="store_true")
    parser.add_argument("--expect", help="independently retained execution plan digest")
    args = parser.parse_args()
    try:
        result = discover(args.store, args.product, args.checkpoint, args.source, chromium=args.chromium, android=args.android, ios=args.ios)
        if args.expect is not None and args.expect != result["sha256"]:
            parser.error("execution plan changed")
    except (ValueError, KeyError, TypeError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
