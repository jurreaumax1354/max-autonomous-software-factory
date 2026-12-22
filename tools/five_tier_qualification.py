"""Run the five local production examples through the existing Factory runtime."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
from threading import Barrier

from factory.core.models import Project, ProjectId
from factory.delivery.contracts import Gate
from factory.quality.contracts import RepairPolicy
from factory.runtime.local import LocalFactory, Objective, check_package, digest
from factory.runtime.readiness import SCAFFOLDS
from factory.runtime.scaffolds import PROGRAMS
from tools.synthetic_factory import SyntheticPermission, objective

PRODUCTS = {
    "queue-planner@1": "Queue Planner",
    "progress-quest@1": "Progress Quest",
    "scene-sim@1": "Orbital Survey",
    "session-sync@1": "Session Sync",
    "immersive-replay@1": "Immersive Replay",
}
PLATFORM_GAPS = {
    "queue-planner@1": "Approved OS/device list, install tests and responsiveness criteria.",
    "progress-quest@1": "Approved UI, device and accessibility matrix; production save policy.",
    "scene-sim@1": "Pinned renderer, target GPU/runtime and visual/export evidence.",
    "session-sync@1": "Approved network host, identity provider and multiplayer/load evidence.",
    "immersive-replay@1": "Approved XR hardware/runtime or enterprise topology and scale evidence.",
}
EXPERIENCE = {
    "queue-planner@1": "Technical queue fixture; no game or human qualification claim.",
    "progress-quest@1": "Human playtesting of progression, clarity and accessibility.",
    "scene-sim@1": "Human evaluation on a rendered product with interaction and accessibility.",
    "session-sync@1": "Technical protocol fixture; no game or human qualification claim.",
    "immersive-replay@1": "Actual device comfort, interaction and accessibility evaluation.",
}


def run_product(root, key, *, denied=frozenset()):
    tier = SCAFFOLDS[key].tier
    specification = Objective(Project(ProjectId(key.split("@")[0]), PRODUCTS[key], tier), key)
    return LocalFactory(SyntheticPermission(root, denied), RepairPolicy(0)).run(specification, root)


def read_job(path):
    info = json.loads((path / "report.json").read_text(encoding="utf-8"))
    audit = path / "audit.jsonl"
    rows = [json.loads(line) for line in audit.read_text(encoding="utf-8").splitlines()]
    if (info["job"] != path.name or info["audit_sha256"] != digest(audit) or not rows
            or any(row["job"] != path.name for row in rows)):
        raise ValueError(f"inconsistent job or audit digest: {path.name}")
    for index, row in enumerate(rows):
        if row["event"] != "assignment":
            continue
        previous = rows[index - 1]
        task = row["assignment"]
        if (index == 0 or previous["event"] != "authorization" or previous["allowed"] is not True
                or previous["principal"] != row["principal"] or previous["action"] != task["task_id"]
                or previous["resource"] != str(path.resolve()) or task["job_id"] != info["job"]):
            raise ValueError(f"assignment lacks matching pre-action decision: {path.name}")
    return info, rows


def assess(root, key, first, repeat, observed_at, environment):
    try:
        original, rows = read_job(first)
        repeated, _ = read_job(repeat)
        manifest_path = first / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        repeated_manifest = json.loads((repeat / "manifest.json").read_text(encoding="utf-8"))
        archive = PROGRAMS[key].archive
        component = SCAFFOLDS[key]
        if (not original["gate_a"] or not repeated["gate_a"] or original["gate_b"]
                or repeated["gate_b"] or original["operational_authorization_verified"]
                or repeated["operational_authorization_verified"]
                or manifest["job"] != first.name or repeated_manifest["job"] != repeat.name
                or manifest["project"] != key.split("@")[0]
                or repeated_manifest["project"] != manifest["project"]
                or original["scaffold"] != key or repeated["scaffold"] != key
                or original["tier"] != component.tier.value or repeated["tier"] != component.tier.value
                or manifest["scaffold"] != key or repeated_manifest["scaffold"] != key
                or manifest["target"] != component.target or repeated_manifest["target"] != component.target
                or not check_package(first, manifest["sha256"])
                or not check_package(repeat, repeated_manifest["sha256"])
                or manifest["sha256"] != repeated_manifest["sha256"]):
            raise ValueError("unexpected gate, package, or reproducibility result")
        gates = {row["gate"]: row for row in rows if row["event"] == "gate"}
        product_gate = gates[Gate.PRODUCT_COMPLETE.value]
        if (product_gate["approved"] is not True
                or product_gate["artifact_sha256"] != manifest["sha256"][archive]
                or product_gate["manifest_sha256"] != digest(manifest_path)
                or gates[Gate.DISTRIBUTION_COMPLETE.value]["approved"] is not False):
            raise ValueError("gate evidence does not bind to the delivery package")
        launch_times = [row["elapsed_ns"] for row in rows
                        if row["event"] == "command" and row["tool"] != "git"]
        if len(launch_times) != len(PROGRAMS[key].cases) or min(launch_times) <= 0:
            raise ValueError("missing executable timing evidence")
    except (KeyError, OSError, ValueError) as exc:
        raise ValueError(f"{key} local assessment failed: {exc}") from exc

    def evidence(path):
        return {"path": path.relative_to(root).as_posix(), "sha256": digest(path)}

    audit = evidence(first / "audit.jsonl")
    package = evidence(manifest_path)
    specs = {
        "Implementation": ("IMPLEMENTED", "PASS", "Resolve the pinned local catalog entry and execute the job graph.",
                           "First-party standard-library scaffold only.", [audit]),
        "Execution": ("EXECUTABLE", "PASS", "Start the archive in fresh isolated Python processes.",
                      "Local Python CLI only.", [audit]),
        "Functional correctness": ("LOCALLY_TESTED", "PASS", "Compare CLI exits and output against ordered product cases.",
                                   "Covers registered fixture behaviors only.", [audit]),
        "Reliability": ("LOCALLY_TESTED", "PASS", "Repeat the job in a fresh workspace and compare all delivery hashes.",
                        "Repeatability only; additional recovery cases are in the tier and shared tests.",
                        [package, evidence(repeat / "manifest.json")]),
        "Security": ("LOCALLY_TESTED", "PASS", "Check same-job authorization before every task assignment.",
                     "Synthetic permission and trusted inputs; no security certification or real provider.", [audit]),
        "Performance": ("PARTIALLY_QUALIFIED", "PASS", "Measure product process wall time per CLI vector.",
                        "Measurement only; no approved threshold or representative hardware.", [audit]),
        "Packaging": ("LOCALLY_TESTED", "PASS", "Verify both manifests and compare delivery file hashes.",
                      "Reproducible delivery files; per-job manifests and audit differ by design.",
                      [package, evidence(repeat / "manifest.json")]),
        "Platform": ("BLOCKED", "BLOCKED", "Requires product-specific platform profile and target test.",
                     PLATFORM_GAPS[key], [package]),
        "Gameplay / experience": (
            "NOT_APPLICABLE" if key in {"queue-planner@1", "session-sync@1"} else "BLOCKED",
            "NOT_APPLICABLE" if key in {"queue-planner@1", "session-sync@1"} else "BLOCKED",
            "Check human evidence applicability for the synthetic objective.",
            EXPERIENCE[key], [package]),
        "Gate A": ("PARTIALLY_QUALIFIED", "PASS", "Evaluate Product Complete for the local fixture.",
                   "No broader platform, gameplay or production qualification.", [audit, package]),
        "Gate B": ("BLOCKED", "BLOCKED", "Confirm local report denies Distribution Complete.",
                   "Owner-approved destination and verified outcome missing.", [audit]),
    }
    results = {
        name: {"state": state, "result": result, "procedure": procedure,
               "limitations": limit, "evidence": refs,
               "unresolved_dependencies": [limit] if state == "BLOCKED" else []}
        for name, (state, result, procedure, limit, refs) in specs.items()
    }
    return {
        "tier": component.tier.value, "scaffold": key, "product": PRODUCTS[key],
        "project_id": manifest["project"], "component_version": component.version,
        "job_id": first.name, "rebuild_job_id": repeat.name, "environment": environment,
        "observed_at": observed_at, "target": component.target,
        "artifact": evidence(first / archive), "audit": audit, "gate_a": original["gate_a"],
        "gate_b": original["gate_b"], "process_elapsed_ns": launch_times, "requirements": results,
    }


def qualify(root: Path):
    root.mkdir(parents=True, exist_ok=False)
    groups = {key: root / key for key in PRODUCTS}
    for directory in groups.values():
        directory.mkdir()
    denied_root = root / "denied"
    repair_root = root / "repair"
    denied_root.mkdir()
    repair_root.mkdir()
    # Coordinate entry to the first wave rather than letting one job finish
    # before the next starts. Each job has an independent fixture and root.
    start = Barrier(len(PRODUCTS) + 1, timeout=15)

    def execute(key, directory, denied=frozenset()):
        start.wait()
        return run_product(directory, key, denied=denied)

    with ThreadPoolExecutor(max_workers=len(PRODUCTS) + 1) as pool:
        first = {key: pool.submit(execute, key, directory) for key, directory in groups.items()}
        denied_job = pool.submit(execute, "session-sync@1", denied_root, frozenset({"build"}))
        first = {key: future.result() for key, future in first.items()}
        denied = denied_job.result()
        rebuilds = dict(zip(groups, pool.map(run_product, groups.values(), groups)))
    denied_info, denied_rows = read_job(denied)
    if (denied_info["gate_a"] or denied_info["gate_b"] or denied_info["repairs"]
            or denied_info["states"].get("build") != "blocked"
            or denied_info["states"].get("inventory") != "passed"
            or not any(row["event"] == "authorization" and row["action"] == "build"
                       and row["allowed"] is False for row in denied_rows)
            or (denied / PROGRAMS["session-sync@1"].archive).exists()):
        raise ValueError("out-of-scope build did not fail closed")

    repair = LocalFactory(SyntheticPermission(repair_root), RepairPolicy(1)).run(
        objective(), repair_root, faulty_fixture=True)
    repair_info, repair_rows = read_job(repair)
    if (not repair_info["gate_a"] or repair_info["gate_b"] or repair_info["repairs"] != 1
            or not any(row["event"] == "task_failure" and row["action"] == "test"
                       and row["error"] == "ProductDefect" for row in repair_rows)):
        raise ValueError("bounded repair control did not recover")

    environment = {"python": platform.python_version(), "os": platform.system(),
                   "architecture": platform.machine(), "authority": "SyntheticPermission (local fixture)"}
    observed = datetime.now(timezone.utc).isoformat()
    report = {
        "assessment_version": "1", "provenance": "CodeRabbit local synthetic qualification",
        "scope": "Synthetic local qualification only; no operational MAX connection.",
        "concurrent_job_count": len(first) + 1,
        "tiers": [assess(root, key, first[key], rebuilds[key], observed, environment) for key in groups],
        "failure_controls": {
            "denied": {"job_id": denied.name, "states": denied_info["states"],
                       "sha256": denied_info["audit_sha256"], "audit": str((denied / "audit.jsonl").relative_to(root))},
            "repaired": {"job_id": repair.name, "repairs": repair_info["repairs"],
                         "sha256": repair_info["audit_sha256"], "audit": str((repair / "audit.jsonl").relative_to(root))},
        },
    }
    (root / "qualification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for all job evidence")
    args = parser.parse_args()
    qualify(args.output)
    print(args.output / "qualification.json")


if __name__ == "__main__":
    main()
