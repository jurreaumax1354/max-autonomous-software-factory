"""Plan or locally qualify Proof World via U01, U02, U03 and U06."""
import argparse
import json
from pathlib import Path

from factory.runtime import first_party_web as web, qualification
from factory.runtime.acceptance import _encode
from factory.runtime.execution_plan import discover
from factory.runtime.local import digest
from factory.runtime.product_intake import reconcile, register
from factory.runtime.sim_distribution import strict_json
from factory.runtime.source_snapshot import inspect_with_contents
from tools import web_production
from tools.bemax_factory_fixture import SyntheticProvider

PRIOR = "3b5818b6cbf19fe90e84dfcba680dec41dbf8fbba8628b6366aaca8fbd13e1cc"


def prepare(store, source, previous=None):
    if store.resolve().is_relative_to(source.resolve()) or source.resolve().is_relative_to(store.resolve()):
        raise ValueError("source and record roots must be disjoint")
    _, files = inspect_with_contents(source)
    web.closure(files)
    product = web.REQUEST["product_id"]
    if previous is not None and not (store / product).exists():
        entry = strict_json(previous.read_bytes())["planning"]["intake"]
        if entry["audit_sha256"] != PRIOR:
            raise ValueError("unknown prior intake")
        folder = store / product
        folder.mkdir(parents=True)
        (folder / "00000001.json").write_bytes(_encode(entry))
        reconcile(store, product, PRIOR, source)
    if previous is not None:
        head = store / product / "00000001.json"
        if strict_json(head.read_bytes())["audit_sha256"] != PRIOR:
            raise ValueError("wrong intake lineage")
    record = register(store, source, web.REQUEST)
    if previous is not None and record["previous"] != PRIOR:
        raise ValueError("wrong intake lineage")
    return discover(store, product, record["audit_sha256"], source, first_party=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("store", type=Path)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--local-test-plan")
    parser.add_argument("--jobs", type=Path)
    args = parser.parse_args()
    if args.jobs and any(args.jobs.resolve().is_relative_to(p.resolve())
                         for p in (args.store, args.source)):
        parser.error("separate jobs directory required")
    try:
        plan = prepare(args.store, args.source, args.previous)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(json.dumps({"stage": "intake/discovery", "verdict": "BLOCKED",
                                     "reason": str(exc)[:256]})) from exc
    if not args.local_test_plan:
        print(json.dumps(plan, indent=2))
        return
    if plan["sha256"] != args.local_test_plan or not args.jobs:
        parser.error("explicit matching execution plan digest and jobs directory required")
    job = web_production.job_id(plan["sha256"], "web")
    args.jobs.mkdir(mode=0o700)
    provider = SyntheticProvider(args.jobs, job=job, project=web.REQUEST["project_id"])
    result = web_production.run(args.store, web.REQUEST["product_id"], plan["plan"]["checkpoint"],
                                args.source, plan, args.jobs, {"web": provider}, first_party=True)
    root = args.jobs / job
    if (result["web"]["verdict"] != "PASS" or
            qualification.reconcile(root, args.source, digest(root / qualification.FILE)) != "LOCAL_ONLY"):
        raise SystemExit(json.dumps({"job": job, "verdict": "BLOCKED", "attempt": result}))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
