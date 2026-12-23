"""Read-only stage evidence from reconciled U06 records."""
import re

from factory.quality.universal import WEB, performance
from factory.runtime.product_intake import _digest


def runtime_stages(record, *, startup_ms=None):
    stages = record["stages"]
    browser = record["target"] in WEB and stages["runtime_smoke"]
    views = record["browser"]["viewports"] if browser else []

    def observed(flag):
        return "LOCAL_PASS" if flag else "NOT_VERIFIED"

    def viewport(field):
        if not views or any(field not in v for v in views):
            return "NOT_VERIFIED"
        return "LOCAL_PASS" if all(v[field] is True for v in views) else "FAILED"

    budget = {} if startup_ms is None else {"startup_ms": startup_ms}
    metrics = performance(budget, record["performance"]["observations"])
    return {
        "contract": "runtime-observation/v1",
        "environment": "browser" if browser else "NOT_VERIFIED",
        "input": observed(stages["interactive"]),
        "persistence": "NOT_VERIFIED",
        "update": observed(stages["update_recovery"]),
        "recovery": observed(stages["update_recovery"]),
        "integrity": observed(stages["integrity_verified"]),
        "browser_deployment": observed(browser),
        "installation": "NOT_VERIFIED",
        "launch": observed(browser),
        "initialization": viewport("initialized"),
        "rendering": viewport("visible"),
        "interaction": observed(stages["interactive"]),
        "audio": "NOT_VERIFIED",
        "state": viewport("counter_step") if stages["interactive"] else "NOT_VERIFIED",
        "update_recovery": observed(stages["update_recovery"]),
        "diagnostics": observed(browser and all(v["errors"] == [] for v in views)),
        "performance": metrics,
        "human_playability": ("NOT_VERIFIED" if record["product"]["product_type"] == "game"
                              else "NOT_APPLICABLE"),
    }


def device_observation(record, report, pin):
    """Read a separately pinned lab observation, never promote Factory acceptance."""
    environments = {"ios-app-store": {"ios-simulator", "physical-ios"},
                    "google-play": {"android-emulator", "physical-android"},
                    "android-direct": {"android-emulator", "physical-android"},
                    "web+pwa": {"installed-pwa"}}
    scope = {k: record[k] for k in ("target", "job", "plan_sha256", "artifact_sha256")}
    if (_digest(report) != pin or report.get("contract") != "runtime-observation/v1"
            or report.get("scope") != scope or not scope["artifact_sha256"]
            or not record["stages"]["local_acceptance"] or not record["stages"]["integrity_verified"]
            or report.get("environment") not in environments.get(scope["target"], set())):
        raise ValueError("unbound runtime evidence")
    # Install an actual derived app, never an archive or a bundle directly.
    installed = report.get("installed_sha256")
    if (not isinstance(installed, str) or not re.fullmatch("[a-f0-9]{64}", installed)
            or (scope["target"] == "android-direct" and installed != scope["artifact_sha256"])
            or (scope["target"] in ("google-play", "ios-app-store") and installed == scope["artifact_sha256"])):
        raise ValueError("invalid installed identity")
    stages = report.get("observations")
    ordered = ("installation", "launch", "initialization", "rendering", "input", "interaction")
    optional = ("audio", "state", "persistence", "update", "recovery", "diagnostics")
    if (not isinstance(stages, dict) or stages.keys() - set(ordered + optional)
            or any(type(v) is not bool for v in stages.values())):
        raise ValueError("invalid observations")
    result = {}
    for stage in ordered + optional:
        if stages.get(stage) is True:
            requires = ordered[:ordered.index(stage)] if stage in ordered else ordered[:3]
            if not all(stages.get(k) is True for k in requires):
                raise ValueError("unproven runtime prerequisite")
        result[stage] = {None: "NOT_VERIFIED", True: "OBSERVED", False: "FAILED"}[stages.get(stage)]
    return {"environment": report["environment"], "observations": result, "pin": pin,
            "performance": performance(report.get("budgets", {}), report.get("measurements", {})),
            "human_playability": "NOT_VERIFIED", "authorizes_delivery": False}
