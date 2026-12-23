"""Reviewed, data-only U02 planning descriptors; no build or distribution verbs."""

from enum import Enum
import re

from factory.runtime.product_intake import TARGETS, _destination, _digest
from factory.runtime.toolchains import compatibility


class AdapterState(str, Enum):
    NOT_FOUND = "ADAPTER_NOT_FOUND"
    DISCOVERED = "ADAPTER_DISCOVERED"
    INCOMPATIBLE = "ADAPTER_INCOMPATIBLE"
    AVAILABLE = "ADAPTER_AVAILABLE"
    READY_FOR_BUILD = "ADAPTER_READY_FOR_BUILD"
    BUILD_QUALIFIED = "ADAPTER_BUILD_QUALIFIED"
    EXPORT_QUALIFIED = "ADAPTER_EXPORT_QUALIFIED"
    DISTRIBUTION_AUTHORIZED = "ADAPTER_DISTRIBUTION_AUTHORIZED"


HOSTS = ["Linux", "Darwin"]
WEB = ["web", "web+pwa"]
LIMITS = {"max_spend_usd": 0, "min_free_bytes": 2**30, "network": False,
          "inherit_environment": False, "source": "read-only", "credentials": False,
          "cpu_memory_timeout": "require approved ceilings before dispatch"}
ORIGIN = "Factory U02 planning policy; Portal 7205d487557dbe105c9640faceef37fdbd2e88aa"


def _recipe(engine, targets, versions, tools, dependencies, config):
    return {"id": engine + "-candidate", "version": "1.0.0", "engine": engine,
            "targets": targets, "versions": versions, "hosts": HOSTS, "tools": tools,
            "dependencies": dependencies, "configuration": config, "limits": LIMITS,
            "artifacts": {t: TARGETS[t][0] for t in targets},
            "verify": ["reopen package", "identity and SHA-256", "target QA"],
            "fail_on": ["scope mismatch", "missing dependencies", "failed validation"],
            "provenance": ORIGIN, "compatibility": "planning only"}


def catalog(*, chromium=False):
    recipes = {
        "static-web": _recipe("static-web", WEB, None, {"python": r"3\.(?:1[1-9]|[2-9]\d)\.\d+"},
                              ["index.html", "local asset closure"], "preserve relative tree"),
        "react-vite": _recipe("react-vite", WEB, r"8\.\d+\.\d+",
                              {"node": r"24\.\d+\.\d+", "npm": r"11\.\d+\.\d+", "vite": r"8\.\d+\.\d+"},
                              ["package-lock.json", "React 19", "offline dependency verification"],
                              "production Vite assets; review typecheck"),
        "flutter": _recipe("flutter", list(TARGETS), r"3\.50\.2",
                           {"flutter": r"3\.50\.2", "dart": None},
                           ["pubspec.lock", "offline plugin verification"], "release per target"),
    }
    adapters = {}
    for target in TARGETS:
        tools = {}
        if target == "ios-app-store":
            tools = {"xcodebuild": None, "codesign": None}
        elif target in ("google-play", "android-direct"):
            tools = dict.fromkeys(["android-sdk", "javac", "gradle", "adb"])
        elif target == "web+pwa":
            tools = {"lighthouse": None}
        compatible = {k: r["id"] for k, r in recipes.items() if target in r["targets"]}
        adapters[target] = {
            **_destination(target), "destination": target, "version": "1.0.0",
            "hosts": ["Darwin"] if target == "ios-app-store" else HOSTS,
            "recipes": compatible, "tools": tools, "provenance": ORIGIN,
            "state": AdapterState.DISCOVERED, "validation_available": False,
            "connected": False,
        }
    if chromium:
        for key in WEB:
            descriptor = adapters[key]
            descriptor.update(version="1.1.0", recipes={"static-web": "static-web-candidate"},
                              tools={"shared-chromium-cli": None},
                              provenance="Factory U03 local Chromium smoke profile only")
    return {"contract": "production-catalog/v1", "recipes": recipes, "adapters": adapters}


# Trusted release pin, not supplied by an intake or computed from imported data.
PIN = "7a3c959702a0e750a2e7101b795fc58e58a1de6a7aec06e32d6f2d016802951c"


def verify_catalog(data, pin):
    if _digest(data) != pin or data["contract"] != "production-catalog/v1":
        raise ValueError("catalog integrity failure")
    for key, recipe in data["recipes"].items():
        if (recipe["engine"] != key or recipe["id"] != key + "-candidate"
                or not re.fullmatch(r"\d+\.\d+\.\d+", recipe["version"])):
            raise ValueError("invalid recipe")
    for key, adapter in data["adapters"].items():
        if (key not in TARGETS or adapter["adapter"] != "package-adapter/v1:" + key
                or adapter["destination"] != key or adapter["connected"]
                or adapter["state"] != AdapterState.DISCOVERED
                or not re.fullmatch(r"\d+\.\d+\.\d+", adapter["version"])):
            raise ValueError("invalid adapter")


CHROMIUM_PIN = 'a3de3de995aa9d5aaaaccbf052a2865ec2618f29e4cea580f74f3920dc4c36ab'


def resolve(data, detection, target, host, *, chromium=False):
    verify_catalog(data, CHROMIUM_PIN if chromium else PIN)
    engine = detection["selected"]
    family = engine["family"] if engine else None
    recipe = data["recipes"].get(family)
    adapter = data["adapters"].get(target)
    gaps = list(detection["blockers"])
    state = AdapterState.DISCOVERED if adapter else AdapterState.NOT_FOUND
    readiness = "NOT_PROBED"
    if not adapter:
        gaps.append("adapter missing")
    elif (not recipe or target not in recipe["targets"]
          or adapter["recipes"].get(family) != recipe["id"]):
        gaps.append("no compatible registered recipe")
        state = AdapterState.INCOMPATIBLE
    else:
        if recipe["versions"] and not re.fullmatch(recipe["versions"], str(engine["version"])):
            gaps.append("unsupported or unknown engine version")
        readiness = compatibility(host, set(adapter["hosts"]) & set(recipe["hosts"]),
                                  recipe["tools"] | adapter["tools"])
        if readiness not in ("READY", "NOT_APPLICABLE"):
            gaps.append("host or tools: " + readiness)
        if gaps:
            state = AdapterState.INCOMPATIBLE
    return {"recipe": recipe if not gaps else None, "candidate": recipe,
            "adapter": adapter, "state": state, "toolchain": readiness,
            "blockers": gaps + ["no qualified build adapter"]}
