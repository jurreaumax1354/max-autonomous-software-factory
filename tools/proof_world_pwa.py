"""Extend a pinned Web custody tree with one synthetic-local PWA execution."""
import argparse
from pathlib import Path

from factory.runtime import first_party_pwa as pwa
from factory.runtime.acceptance import _encode, _publish
from factory.runtime.local import digest
from factory.runtime.product_intake import _digest
from factory.runtime.sim_distribution import strict_json
from factory.runtime.web_package import verify_package
from tools import consolidated_export as export

TARGET = pwa.TARGET


def prepare(custody, eligibility):
    store, source, jobs = custody / "accepted-store", custody / "input/source", custody / "jobs"
    prior = export.reconcile(store, source, jobs, pwa.INDEX)
    web = prior["branches"]["web"]
    if not web["local_pass"]:
        raise ValueError("Web prerequisite lost")
    parent = strict_json((jobs / "job.json").read_bytes())
    if _digest(parent) != prior["job_sha256"]:
        raise ValueError("changed parent")
    execution = pwa.bind(parent, eligibility)
    return {"contract": pwa.CONTRACT, "eligibility": eligibility, "execution": execution,
            "authorization_mode": "synthetic-local", "pathway": "first-party-max",
            "required": ["web", TARGET], "optional": [],
            "branches": {"web": web["job"], TARGET: export.branch_id(execution["sha256"], TARGET)}}


def index(custody, root, job, pin):
    store, source = custody / "accepted-store", custody / "input/source"
    if _encode(job) != _encode(prepare(custody, pwa.decision())):
        raise ValueError("invalid PWA job")
    execution = job["execution"]
    claim = store / (".u07-" + execution["sha256"])
    if (claim.is_symlink() or claim.read_bytes() != _encode({"job_sha256": _digest(job)})
            or (root / "job.json").read_bytes() != _encode(job)):
        raise ValueError("unmatched PWA claim")
    prior = export.reconcile(store, source, custody / "jobs", pwa.INDEX)
    row = export._observe(root, execution, TARGET, *export._snapshot(store, source, job), pin)
    if (not row["local_pass"] or not prior["branches"]["web"]["local_pass"]
            or row["artifact_sha256"] != execution["plan"]["expected_artifact_sha256"]):
        raise ValueError("unqualified branch")
    rows = {"web": prior["branches"]["web"], TARGET: dict(row, required=True)}
    plan = execution["plan"]
    return dict(contract=pwa.CONTRACT, job_sha256=_digest(job), parent_index_sha256=pwa.INDEX,
                product=plan["product"]["product_id"], version=plan["product"]["product_version"],
                source_sha256=plan["source_sha256"], intake_id=plan["intake_id"],
                eligibility_sha256=plan["eligibility_sha256"], authorization_mode=job["authorization_mode"],
                production_plan_sha256=plan["production_plan_sha256"],
                branches=rows, required=job["required"], execution_sha256=execution["sha256"],
                verdict=export.verdict(job["required"], rows), delivery_accepted=False,
                gate_b_ext="BLOCKED", roots={"web": "jobs", TARGET: root.name})


def reconcile(custody, root, checkpoint):
    path = root / "index.json"
    if (root.is_symlink() or (root / "job.json").is_symlink()
            or path.is_symlink() or digest(path) != checkpoint):
        raise ValueError("untrusted PWA checkpoint")
    job = prepare(custody, pwa.decision())
    pin = digest(root / job["branches"][TARGET] / "qualification.json")
    rebuilt = index(custody, root, job, pin)
    if _digest(rebuilt) != checkpoint:
        raise ValueError("inconsistent PWA evidence")
    return rebuilt


def run(custody, root, job, provider):
    if type(provider) is not export.SyntheticProvider or root.exists():
        raise ValueError("new workspace and local provider required")
    expected = prepare(custody, pwa.decision())
    if _encode(job) != _encode(expected):
        raise ValueError("unapproved derivative")
    job = expected
    store, source = custody / "accepted-store", custody / "input/source"
    if any(root.resolve().is_relative_to(p.resolve()) for p in (store, source, custody / "jobs")):
        raise ValueError("overlapping workspace")
    execution = job["execution"]
    plan = execution["plan"]
    current = export.discover(store, "proof-world", plan["checkpoint"], source, first_party=True)
    if current["sha256"] != plan["u02_sha256"]:
        raise ValueError("Web discovery or environment changed")
    snapshot, files = export._snapshot(store, source, job)
    web = export.reconcile(store, source, custody / "jobs", pwa.INDEX)["branches"]["web"]
    base = verify_package(custody / "jobs" / web["job"] / "site.zip", web["inventory"])

    def guard():
        if _encode(prepare(custody, pwa.decision())) != _encode(job):
            raise ValueError("scope changed")

    claim = store / (".u07-" + execution["sha256"])
    _publish(claim, _encode({"job_sha256": _digest(job)}), guard)
    root.mkdir(mode=0o700)
    _publish(root / "job.json", _encode(job), guard)
    export.web.branch(root, execution, TARGET, provider, files, {plan["web_checkpoint"]},
                      None, base, snapshot=snapshot, revalidate=guard)
    folder = root / job["branches"][TARGET]
    result = index(custody, root, job, digest(folder / "qualification.json"))

    def check_evidence():
        pin = result["branches"][TARGET]["qualification_sha256"]
        if index(custody, root, job, pin) != result:
            raise ValueError("branch changed during consolidation")

    _publish(root / "index.json", _encode(result), check_evidence)
    return reconcile(custody, root, _digest(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("custody", type=Path)
    parser.add_argument("--synthetic", action="store_true", required=True)
    args = parser.parse_args()
    output = args.custody / "pwa"
    request = prepare(args.custody, pwa.decision())
    local = export.SyntheticProvider(output, job=request["branches"][TARGET], project="max-games")
    print(_digest(run(args.custody, output, request, local)))
