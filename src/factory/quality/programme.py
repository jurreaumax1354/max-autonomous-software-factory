"""Read-only stage evidence from reconciled U06 records."""
from factory.quality.universal import WEB, performance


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
