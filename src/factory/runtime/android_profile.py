"""U04 planning profile. Never load a Gradle plugin or execute a wrapper."""

from enum import Enum
import os
from pathlib import Path
import re
import shutil

from factory.runtime.product_intake import _destination, _digest

PROFILE = "android-native-fixture/v1"
PLAY = "google-play"
DIRECT = "android-direct"
OUTPUTS = {PLAY: "product.aab", DIRECT: "product.apk"}
ENGINES = {
    "android": "API 35 Java activity, no external dependencies; Kotlin blocked",
    "flutter": "Flutter SDK and verified offline plugin closure required",
    "react-native": "React Native runtime, Gradle plugin and JS closure unverified",
    "unity": "Unity Android export and editor unverified",
}
ROOT = Path("/opt/android-sdk")
BUILD = ROOT / "build-tools/35.0.0"
SDK = ROOT / "platforms/android-35/android.jar"
BUNDLE = Path("/opt/bundletool/bundletool.jar")
COMMON = ["java", "javac", "keytool", "android.jar", "aapt2", "d8"]
EXTRA = {PLAY: ["bundletool.jar", "jarsigner"], DIRECT: ["apksigner", "zipalign"]}
MANIFEST = "app/src/main/AndroidManifest.xml"
GRADLE = "app/build.gradle"
JAVA = "app/src/main/java/MainActivity.java"


class Signing(str, Enum):
    UNSIGNED = "unsigned"
    DEBUG = "debug-signed"
    TEST = "test-signed"
    PRODUCTION = "production-signed"


def signing_policy(mode):
    if Signing(mode) is not Signing.TEST:
        raise ValueError("only disposable test signing is supported")
    return {"requested": mode, "production_credentials": "not requested",
            "production_ready": False, "reuse": False}


def tools():
    # Probe only trusted host locations. No automated SDK selection or provisioning.
    paths = {name: shutil.which(name, path="/usr/local/bin:/usr/bin")
             for name in ("java", "javac", "keytool", "jarsigner")}
    for name in ("aapt2", "d8", "zipalign", "apksigner"):
        path = BUILD / name
        paths[name] = str(path) if path.is_file() and os.access(path, os.X_OK) else None
    for path in (SDK, BUNDLE):
        paths[path.name] = str(path) if path.is_file() else None
    return paths


def manifest(app, version, code):
    return (f'<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="{app}" '
            f'android:versionCode="{code}" android:versionName="{version}">'
            '<uses-sdk android:minSdkVersion="24" android:targetSdkVersion="35"/>'
            '<application android:label="@string/app_name" android:allowBackup="false">'
            '<activity android:name=".MainActivity" android:exported="true">'
            '<intent-filter><action android:name="android.intent.action.MAIN"/>'
            '<category android:name="android.intent.category.LAUNCHER"/></intent-filter>'
            '</activity></application></manifest>').encode()


def native_inputs(files, request):
    # An intentionally narrow declarative grammar. Never copy the Gradle file into a worker.
    gradle = files.get(GRADLE, b"").decode()
    if re.search(r"signing|keystore|storeFile|password", gradle, re.I):
        raise ValueError("signing configuration forbidden")
    match = re.fullmatch(
        r'\s*plugins\s*\{\s*id "com.android.application"\s*\}\s*'
        r'android\s*\{\s*compileSdk 35\s+defaultConfig\s*\{\s*'
        r'applicationId "([a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)+)"\s+'
        r'minSdk 24\s+targetSdk 35\s+versionCode ([1-9][0-9]{0,9})\s+'
        r'versionName "([0-9]+(?:\.[0-9]+){0,3})"\s*\}\s*\}\s*', gradle)
    if not match:
        raise ValueError("invalid identity or unsupported Gradle configuration")
    app, code, version = match.groups()
    if len(app) > 150 or int(code) > 2100000000 or version != request["product_version"]:
        raise ValueError("invalid application ID or version mismatch")
    if files.get(MANIFEST) != manifest(app, version, code):
        raise ValueError("manifest does not match pinned identity and resource policy")
    if any(p.endswith(".kt") for p in files):
        raise ValueError("Kotlin recipe unavailable")
    if set(files) != {GRADLE, MANIFEST, JAVA, "app/src/main/res/values/strings.xml"}:
        raise ValueError("missing resource or unreviewed dependencies")
    source = files[JAVA].decode()
    if not source.startswith("package " + app + ";") or "class MainActivity " not in source:
        raise ValueError("activity identity mismatch")
    label = files["app/src/main/res/values/strings.xml"]
    if not re.fullmatch(rb'<resources><string name="app_name">[A-Za-z0-9 _-]{1,60}</string></resources>', label):
        raise ValueError("invalid resource")
    return {"application_id": app, "version_code": int(code), "version_name": version,
            "min_sdk": 24, "target_sdk": 35, "dependencies": ["android-35/android.jar"]}


def descriptors():
    result = {}
    for target, filename in OUTPUTS.items():
        recipe = {"id": PROFILE + "/" + target, "version": "1.0.0", "engine": "android",
                  "requires": COMMON + EXTRA[target], "build_tools": "35.0.0",
                  "jdk": 17, "output": filename, "signing": Signing.TEST}
        result[target] = {"recipe": recipe, "adapter": {**_destination(target),
                          "destination": target, "version": "android-local/1", "connected": False}}
    return result


PIN = '8b74dce5e061ba0a6e05619bdb72518732d5f76ab45826366209d5015fd763da'


def resolve_android(request, snapshot, files, detection, host, *, unsigned=False):
    registry = descriptors()
    if _digest(registry) != PIN:
        raise ValueError("Android catalog integrity failure")
    if set(request["targets"]) - OUTPUTS.keys():
        raise ValueError("Android-only plan required")
    family = (detection["selected"] or {}).get("family")
    if any("react-native" in group for group in snapshot["dependencies"].values()):
        family = "react-native"
    gaps = []
    identity = None
    if family != "android":
        gaps.append(ENGINES.get(family, "unknown or conflicting engine"))
    elif request.get("engine") and request["engine"] not in (["android"], ["Gradle"]):
        gaps.append("engine declaration mismatch")
    else:
        try:
            identity = native_inputs(files, request)
        except ValueError as exc:
            gaps.append(str(exc))
    paths = tools()
    branches = {}
    for target in request["targets"]:
        descriptor = registry[target]
        if unsigned:
            recipe = descriptor["recipe"]
            recipe.update(signing=Signing.UNSIGNED, id=recipe["id"] + "/unsigned",
                          requires=[n for n in recipe["requires"] if n not in ("keytool", "apksigner", "jarsigner")])
        missing = [name for name in descriptor["recipe"]["requires"] if not paths[name]]
        reasons = gaps + ["missing: " + name for name in missing]
        if not host["disk_1gib"] or host["os"] != "Linux":
            reasons.append("unsupported Android worker host")
        branches[target] = {
            "detected": family, "declared": request.get("engine"), "identity": identity,
            "source_dependencies_checked": identity is not None,
            "candidate": descriptor["recipe"], "adapter": descriptor["adapter"],
            "recipe": None if reasons else descriptor["recipe"], "blockers": reasons,
            "tool_paths": {k: paths[k] for k in descriptor["recipe"]["requires"]},
            "state": "ADAPTER_INCOMPATIBLE" if reasons else "ADAPTER_DISCOVERED",
            "build_executed": False, "package_validated": False, "export_qualified": False,
        }
    return branches
