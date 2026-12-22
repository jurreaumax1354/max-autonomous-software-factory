"""Conservative host inventory; no SDK launchers, downloads or project cwd."""

from enum import Enum
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys


class Readiness(str, Enum):
    READY = "READY"
    PARTIAL = "PARTIAL"
    MISSING = "MISSING"
    INCOMPATIBLE = "INCOMPATIBLE"
    NOT_PROBED = "NOT_PROBED"
    NOT_APPLICABLE = "NOT_APPLICABLE"


ROOTS = ("/usr/local/bin", "/usr/bin")
# Only fixed, host-managed binaries may run. SDK wrappers can bootstrap on first use.
COMMANDS = {"node": "--version", "gcc": "-dumpfullversion"}
PRESENCE = ("flutter", "dart", "java", "javac", "gradle", "adb", "sdkmanager", "vite",
            "tsc", "xcodebuild", "codesign", "lighthouse", "godot", "unity", "UnrealEditor")


def _probe(tool):
    path = shutil.which(tool, path=os.pathsep.join(ROOTS))
    if not path:
        return {"status": "MISSING"}
    if tool not in COMMANDS:
        return {"status": "PARTIAL", "path": path}
    try:
        result = subprocess.run([path, COMMANDS[tool]], cwd="/", env={"LC_ALL": "C"},
                                stdin=subprocess.DEVNULL, capture_output=True, timeout=2)
    except (OSError, subprocess.TimeoutExpired):
        return {"status": "NOT_PROBED", "reason": "failed or timed out"}
    value = result.stdout.strip().removeprefix(b"v")
    if result.returncode or not re.fullmatch(rb"\d+\.\d+\.\d+", value):
        return {"status": "PARTIAL", "reason": "unverified version"}
    return {"status": "READY", "path": path, "version": value.decode()}


def probe():
    tools = {name: _probe(name) for name in (*COMMANDS, *PRESENCE)}
    tools["python"] = {"status": "READY", "version": platform.python_version()}
    tools["npm"] = _probe("npm")
    if tools["npm"].get("path") == "/usr/local/bin/npm":
        package = Path("/usr/local/lib/node_modules/npm/package.json")
        try:
            version = json.loads(package.read_bytes())["version"]
            if isinstance(version, str) and re.fullmatch(r"\d+\.\d+\.\d+", version):
                tools["npm"].update(status="READY", version=version)
        except (OSError, ValueError, TypeError, KeyError):
            pass
    sdk = Path("/opt/android-sdk")
    tools["android-sdk"] = {"status": "PARTIAL" if (sdk / "platforms").is_dir() else "MISSING"}
    # Hash a resource threshold, not constantly changing free bytes.
    return {"os": platform.system(), "arch": platform.machine(), "tools": tools,
            "disk_1gib": shutil.disk_usage("/").free >= 2**30,
            "configured": {key: bool(os.environ.get(key)) for key in
                           ("ANDROID_HOME", "ANDROID_SDK_ROOT", "JAVA_HOME", "FLUTTER_ROOT")}}


def compatibility(host, systems, required):
    if host["os"] not in systems or not host["disk_1gib"]:
        return "INCOMPATIBLE"
    for tool, version in required.items():
        observation = host["tools"].get(tool, {"status": "NOT_PROBED"})
        if observation["status"] != "READY":
            return observation["status"]
        if version and not re.fullmatch(version, observation.get("version", "")):
            return "INCOMPATIBLE"
    return "READY" if required else "NOT_APPLICABLE"
