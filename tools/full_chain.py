"""Run the local BEEMAX → Factory → ICV → MAX-SIM qualification, Queue Planner first."""

import argparse
import json
import os
from pathlib import Path
import subprocess
from uuid import uuid4

from factory.core.models import JobId
from factory.runtime.icv_inspection import ENVIRONMENT, IDENTITY
from factory.runtime.local import FIXTURE_DIGESTS, check_package, digest
from factory.runtime.scaffolds import PROGRAMS
from tools.bemax_factory_fixture import PRODUCTS, chain_request
from tools.sim_distribution_exercise import OpenSslFixtureTrust


def require(condition, message):
    if not condition:
        raise ValueError(message)


def reconcile(root, request, trace):
    job = request["correlation_id"]
    ack, *status, result = trace["traces"]
    require(trace["portalToolExecutor"] and ack["state"] == "accepted" and status
            and status[-1]["state"] == result["state"] == "completed", "missing execution evidence")
    for row in trace["traces"]:
        require(row["job_id"] == row["correlation_id"] == job and row["gate_b_ext"] == "BLOCKED"
                and all(row[k] == request[k] for k in (
                    "request_id", "product_id", "product_version", "tier", "target")), "foreign job")
    for name in ("audit", "artifact", "report", "manifest"):
        ref = result[name]
        require(check_package(root, {ref["path"]: ref["sha256"]}), f"changed {name}")
    artifact = result["artifact"]["sha256"]
    manifest = json.loads((root / "manifest.json").read_bytes())
    require(manifest["job"] == job and manifest["scaffold"] == request["scaffold"]
            and check_package(root, manifest["sha256"])
            and manifest["sha256"][result["artifact"]["path"]] == artifact == FIXTURE_DIGESTS[request["scaffold"]],
            "wrong package")
    rows = [json.loads(line) for line in (root / "audit.jsonl").read_bytes().splitlines()]
    require(all(r["job"] == job for r in rows) and result["authorization"]
            and all(r["allowed"] for r in result["authorization"]), "authorization mismatch")
    require(result["icv_events"] == [r for r in rows if r["event"].startswith("icv_")], "ICV audit mismatch")
    before, dispatch, after, accepted = result["icv_events"]
    require(before["allowed"] and after["allowed"] and dispatch["event"] == "icv_dispatch"
            and accepted["result"]["sha256"] == artifact and accepted["result"]["icv_id"] == IDENTITY
            and accepted["assignment"]["assignment_id"] == f"assignment-{job}"
            and accepted["environment"] == ENVIRONMENT, "ICV inspection failed")
    gate = result["gate_a"]
    require(gate["result"] == "PASSED" and gate["audit"] == result["audit"]
            and any(r["event"] == "gate" and r["approved"] and r.get("artifact_sha256") == artifact
                    and r.get("manifest_sha256") == result["manifest"]["sha256"] for r in rows),
            "Gate A mismatch")
    sim = result["gate_b_sim"]
    require(sim["result"] == "GATE_B_SIM_PASSED" and sim["status"] == "published"
            and sim["environment"] == "SIMULATED" and sim["decision_id"]
            and check_package(root, sim["references"]), "unverified simulation")
    body = (root / "sim-receipt.json").read_bytes()
    trust = OpenSslFixtureTrust(root / "sim-fixture-public-key.pem")
    require(trust.authentic(body, (root / "sim-receipt.sig").read_bytes()), "invalid archived signature")
    receipt = json.loads(body)
    scope = receipt["scope"]
    events = [e["status"] for e in receipt["events"]]
    require(scope["job_id"] == job and scope["product_id"] == request["product_id"]
            and scope["release_candidate"] == request["product_version"] and scope["platform"] == request["target"]
            and scope["destination"] == "max-sim:local-distribution" and receipt["issuer"] == "sim-fixture-worker"
            and receipt["environment"] == "SIMULATED" and scope["package_sha256"] == artifact
            and receipt["manifest_sha256"] == result["manifest"]["sha256"]
            and events == ["validated", "submitted", "accepted", "published"], "receipt mismatch")
    return dict(product=request["product_name"], request=request, readback=result, events=events,
                destination=scope["destination"], issuer=receipt["issuer"],
                reused=any(r["event"] == "archive_reused" for r in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("portal", type=Path)
    parser.add_argument("tools", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--qualification", type=Path)
    args = parser.parse_args()
    args.output.mkdir(exist_ok=False)
    cache = {}
    if args.qualification:
        for tier in json.loads(args.qualification.read_bytes())["tiers"]:
            path = (args.qualification.parent / tier["artifact"]["path"]).resolve()
            require(path.is_relative_to(args.qualification.parent.resolve()) and tier["gate_a"]
                    and digest(path) == tier["artifact"]["sha256"], "invalid accepted artifact")
            cache[path.parent.parent.name] = path

    results = []
    for key in PRODUCTS:
        job = JobId("synthetic-" + uuid4().hex)
        request = chain_request(key, job)
        chain = dict(request_id=request["request_id"], archive=PROGRAMS[key].archive,
                     payload={k: v for k, v in request.items() if k not in {"request_id", "version", "bemax_id"}})
        env = dict(os.environ, MAX_CHAIN_REQUEST=json.dumps(chain), MAX_CHAIN_SCAFFOLD=key,
                   MAX_CHAIN_JOB=job, MAX_ICV_FIXTURE="1", MAX_CHAIN_CACHE=str(cache.get(key, "")))
        trace = subprocess.check_output(
            ["node", args.portal / "scripts/beemax-python-factory-fixture.mjs", args.tools,
             Path.cwd(), args.output.resolve()], env=env, timeout=30)
        root = args.output / job
        (root / "trace.json").write_bytes(trace)
        record = reconcile(root, request, json.loads(trace))
        results.append(record)
        (args.output / "results.json").write_text(json.dumps(results, indent=2) + "\n")
        print(key, job, record["readback"]["gate_b_sim"]["result"], flush=True)


if __name__ == "__main__":
    main()
