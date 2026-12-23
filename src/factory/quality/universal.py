"""U06 local policy selection. Neither a capability declaration nor a budget is a grant."""
from math import isfinite
import re

from factory.runtime.product_intake import TARGETS
from factory.runtime.readiness import Maturity

WEB = {"web", "web+pwa"}
NATIVE = ("MAX RENDER", "MAX PHYSICS ENGINE", "MVE", "MAX-SIM", "MGR",
          "MAX-ANIMATION", "MAX-MOTION", "MAX-CORE", "MAX PLAY")


def register_adapter(registry, name, version, destinations, capabilities):
    """Planning metadata only. No plug-in import, scheduler or authority."""
    if (name not in NATIVE or not re.fullmatch(r"\d+\.\d+\.\d+", version)
            or not destinations or set(destinations) - (TARGETS.keys() | {"desktop"})
            or not capabilities or not all(isinstance(c, str) and c.strip() for c in capabilities)
            or (name, version) in registry):
        raise ValueError("invalid or duplicate native descriptor")
    registry[name, version] = {"destinations": sorted(set(destinations)),
                               "capabilities": sorted(set(capabilities)), "maturity": Maturity.PLANNED}


BASE = {"unit", "integration", "end_to_end", "ui", "accessibility", "security",
        "performance", "memory", "crash", "compatibility", "runtime_health",
        "privacy", "licenses", "platform_policy", "package_integrity"}
EXTRA = {
    "web": {"browser"}, "web+pwa": {"browser", "install_offer", "offline", "update"},
    "ios-app-store": {"installation", "upgrade", "entitlements", "device", "signing"},
    "google-play": {"installation", "upgrade", "bundle_splits", "permissions", "device", "signing"},
    "android-direct": {"installation", "upgrade", "permissions", "device", "signing"},
    "desktop": {"installation", "upgrade", "desktop_runtime"},
}
WORKLOADS = {
    "2d": {"frame_rate"}, "3d": {"frame_rate", "gpu", "rendering"},
    "multiplayer": {"latency", "reconnect", "synchronization"},
    "simulation": {"simulation_validity", "repeatability"},
    "immersive": {"comfort", "tracking", "frame_rate", "gpu"},
}


def gates(product, engine, target, *, profiles=(), additional=()):
    selected = BASE | EXTRA[target] | set(additional)
    if engine != "static-web":
        selected.add("engine_runtime")
    workloads = set(profiles)
    if product["product_type"] == "game":
        selected.update(("interactive", "human_playability"))
        workloads.add("3d" if product.get("tier") == "advanced" else "2d")
    if product.get("tier") == "connected" or product.get("network"):
        workloads.add("multiplayer")
    if product.get("tier") == "enterprise_immersive":
        workloads.update(("simulation", "immersive"))
    for workload in workloads:
        selected.update(WORKLOADS[workload])
    return dict.fromkeys(sorted(selected), "NOT_VERIFIED")


METRICS = {"startup_ms", "fps", "render_ms", "memory_bytes", "cpu_pct", "gpu_pct",
           "latency_ms", "asset_bytes", "storage_bytes", "battery_pct_hour",
           "crash_rate", "stable_session_rate"}


def performance(budgets, measurements):
    """Explicit product budgets, never default policy. Missing observations cannot pass."""
    if (budgets.keys() | measurements.keys()) - METRICS:
        raise ValueError("unsupported metric")
    for name, value in (*budgets.items(), *measurements.items()):
        if (type(value) not in (float, int) or not 0 <= value <= 2**63 or not isfinite(value)
                or (name.endswith("_rate") and value > 1)
                or (name in {"cpu_pct", "gpu_pct"} and value > 100)):
            raise ValueError("invalid metric")
    results = {}
    for name, limit in budgets.items():
        if name not in measurements:
            results[name] = "NOT_VERIFIED"
            continue
        observed = measurements[name]
        ok = observed >= limit if name in {"fps", "stable_session_rate"} else observed <= limit
        results[name] = "PASS" if ok else "FAIL"
    return {"budgets": budgets, "observations": measurements, "results": results}


def browser_checks(checks, evidence, target):
    """Only for evidence already bound to an accepted Web artifact and audit."""
    views = evidence["viewports"]
    if ([view["width"] for view in views] != [375, 1280]
            or not all(v["ok"] is True and v["errors"] == [] for v in views)
            or evidence["mime"]["ok"] is not True):
        raise ValueError("incomplete browser checks")
    checks["browser"] = checks["runtime_health"] = "LOCAL_PASS"
    if all(v["buttons"] > 0 and v.get("interaction") is True for v in views):
        checks["ui"] = "LOCAL_PASS"
        if "interactive" in checks:
            checks["interactive"] = "LOCAL_PASS"
    if target == "web+pwa":
        lifecycle = evidence["lifecycle"]
        for gate, keys in {"install_offer": ["install", "controlled"], "offline": ["offline", "offline_launch"],
                           "update": ["interrupted", "updated", "restored", "corrupt_cache"]}.items():
            if not all(lifecycle[k]["ok"] is True for k in keys):
                raise ValueError("missing PWA proof")
            checks[gate] = "LOCAL_PASS"
    return max(v["load_ms"] for v in views)


def lifecycle(product, checks, packaged, accepted):
    """Local smoke is independent of distribution and full platform qualification."""
    def observed(key):
        return accepted and checks.get(key) == "LOCAL_PASS"

    launch = observed("browser") or observed("installation")
    runtime = launch and observed("runtime_health")
    interactive = runtime and observed("ui")
    game = product["product_type"] == "game"
    return {"package_generated": packaged, "integrity_verified": observed("package_integrity"),
            "destination_qualified": False, "authorized_delivery": False, "installed_or_launched": launch,
            "runtime_smoke": runtime, "interactive": interactive,
            "playability": interactive and observed("human_playability") if game else "NOT_APPLICABLE",
            "update_recovery": runtime and (observed("update") or observed("upgrade")),
            "local_acceptance": accepted, "next_stage_authorized": False}


def review(record, *, budgets, reports=(), profiles=(), additional=()):
    """Evaluate operator-pinned local test outputs, never promote the acceptance record.

    Each report is (raw JSON bytes, digest independently retained by the trusted
    test harness). Input is local test evidence, never an owner or policy approval.
    """
    from factory.runtime.acceptance import _hash
    from factory.runtime.sim_distribution import strict_json

    product = record["product"]
    engine = (record["environment"]["engine"]["selected"] or {}).get("family")
    checks = gates(product, engine, record["target"], profiles=profiles, additional=additional)
    checks.update(record["quality_gates"])
    scope = {key: record[key] for key in ("job", "target", "transaction", "plan_sha256", "artifact_sha256")}
    if record["disposition"] != "LOCAL_ONLY" or not all(scope.values()):
        raise ValueError("unconfirmed artifact")
    evidence = {}
    reserved = {"performance", "licenses", "privacy", "platform_policy", "human_playability",
                "package_integrity", "signing", "entitlements", "permissions"}
    for raw, pin in reports:
        if _hash(raw) != pin:
            raise ValueError("test digest mismatch")
        row = strict_json(raw)
        if not isinstance(row, dict) or row.get("scope") != scope:
            raise ValueError("test scope mismatch")
        gate = row.get("gate")
        if (not isinstance(gate, str) or gate not in checks or gate in reserved or gate in evidence
                or type(row.get("passed")) is not bool or not row.get("procedure")):
            raise ValueError("invalid test evidence")
        evidence[gate] = pin
        checks[gate] = "LOCAL_PASS" if row["passed"] and checks[gate] != "FAIL" else "FAIL"
    measured = performance(budgets, record["performance"]["observations"])
    outcomes = set(measured["results"].values())
    if outcomes:
        checks["performance"] = ("FAIL" if "FAIL" in outcomes else
                                 "LOCAL_PASS" if outcomes == {"PASS"} else "NOT_VERIFIED")
    return {"scope": scope, "quality_gates": checks, "reports": evidence, "performance": measured,
            "execution_authorized": False}
