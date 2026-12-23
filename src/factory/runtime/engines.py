"""Source evidence only. No dependency resolution by execution."""

from pathlib import Path
import re

from factory.runtime.sim_distribution import strict_json

# Recognizers are independent: multiple primary engines block automatic selection.
ENGINES = {
    "counter": "counter/v1",
    "static-web": "static HTML", "react-vite": "npm/Vite", "flutter": "Flutter/Dart",
    "android": "Gradle", "ios": "Xcode", "unity": "Unity Editor",
    "unreal": "Unreal Build Tool", "godot": "Godot",
}


def detect(snapshot, files, declared):
    matches = []
    gaps = []
    modules = []
    sdk_requirements = []
    platforms = []
    languages = set(snapshot["languages"])
    dependencies = snapshot["dependencies"]

    def add(family, paths, version=None, confidence="high"):
        matches.append({"family": family, "build_system": ENGINES[family],
                        "version": version, "confidence": confidence, "evidence": sorted(paths)})

    def text(name):
        return files.get(name, b"").decode()

    if snapshot["build_system_hint"] == "counter":
        if strict_json(files["counter.json"]).get("contract") != "counter/v1":
            raise ValueError("unknown counter version")
        add("counter", ["counter.json"], "1")
    if "package.json" in files:
        names = set().union(*dependencies.values())
        if {"react", "vite"} <= names:
            packages = strict_json(files["package-lock.json"])["packages"]

            def locked(name):
                value = packages.get("node_modules/" + name, {})
                return value.get("version") if isinstance(value, dict) else None

            add("react-vite", ["package.json", "package-lock.json"], locked("vite"))
            modules.append({"name": "react", "version": locked("react")})
            if not re.fullmatch(r"19\.\d+\.\d+", str(locked("react"))):
                gaps.append("unsupported React version")
            build = strict_json(files["package.json"]).get("scripts", {}).get("build")
            if build not in ("vite build", "tsc --noEmit && vite build"):
                gaps.append("unrecognized Vite build configuration")
            gaps.append("offline npm dependency closure unverified")
        else:
            gaps.append("unsupported npm project")
    if "pubspec.yaml" in files:
        # Recognize a narrow block syntax; never evaluate YAML constructors.
        pubspec = text("pubspec.yaml")
        if (files.get("lib/main.dart") and
                re.search(r"(?m)^  flutter:\s*\n    sdk: flutter\s*$", pubspec)):
            environment = re.search(r"(?m)^environment: *\n((?:  [^\n]*\n?)+)", pubspec)
            constraints = environment[1] if environment else ""
            sdk_requirements = re.findall(r"(?m)^  (?:sdk|flutter): [^\n]+", constraints)
            pins = re.findall(r"(?m)^  flutter: ['\"]?(\d+\.\d+\.\d+)['\"]? *$", constraints)
            add("flutter", ["pubspec.yaml", "lib/main.dart"], pins[0] if len(pins) == 1 else None)
            block = re.search(r"(?m)^dependencies: *\n((?:  [^\n]*\n?)+)", pubspec)
            if block:
                modules.extend({"name": name, "version": None} for name in
                               re.findall(r"(?m)^  ([a-z]\w*):", block[1]) if name != "flutter")
            gaps.append("pub dependency and plugin closure unverified")
            if "pubspec.lock" not in files:
                gaps.append("missing pubspec.lock")
        else:
            gaps.append("unrecognized pubspec or missing Flutter entry")
    for prefix in ("", "android/"):
        manifest = prefix + "app/src/main/AndroidManifest.xml"
        gradle = [prefix + "app/build.gradle" + ext for ext in ("", ".kts")]
        paths = [p for p in gradle if files.get(p)]
        if manifest in files or paths:
            platforms.extend(paths)
            if manifest in files:
                platforms.append(manifest)
            if not paths or "<manifest" not in text(manifest):
                gaps.append("incomplete Android project")
            elif not prefix and languages & {"Java", "Kotlin"}:
                add("android", [manifest, *paths])
    for path in sorted(files):
        if path.endswith(".xcodeproj/project.pbxproj"):
            platforms.append(path)
            if "PBXNativeTarget" not in text(path):
                gaps.append("unrecognized Xcode project")
            elif not path.startswith("ios/") and languages & {"Swift", "Objective-C"}:
                add("ios", [path])
        if path.endswith(".uproject"):
            doc = strict_json(files[path])
            if not isinstance(doc, dict) or not isinstance(doc.get("EngineAssociation"), str):
                raise ValueError("invalid Unreal descriptor")
            add("unreal", [path], doc["EngineAssociation"], "marker only")
    unity = "ProjectSettings/ProjectVersion.txt"
    version = re.search(r"(?m)^m_EditorVersion: (\S+)", text(unity))
    if version:
        add("unity", [unity], version[1], "marker only")
    if "[application]" in text("project.godot"):
        add("godot", ["project.godot"], confidence="marker only")
    if snapshot["build_system_hint"] == "static-web" and not matches and not gaps:
        if (languages - {"HTML", "CSS", "JavaScript"} or platforms
                or any(n.endswith((".godot", "ProjectVersion.txt")) for n in files)):
            gaps.append("ambiguous static source")
        gaps.extend(snapshot["findings"])
    if snapshot["build_system_hint"] == "static-web" and not matches and not gaps:
        add("static-web", ["index.html"], confidence="inferred")
    selected = matches[0] if len(matches) == 1 else None
    if not selected:
        gaps.append("conflicting engines" if matches else "unknown engine")
    elif declared and declared not in ([selected["family"]], [selected["build_system"]]):
        gaps.append("engine declaration mismatch")
    native = sorted(n for n in files if Path(n).suffix in (".java", ".kt", ".swift", ".m", ".podspec"))
    if native:
        gaps.append("native modules require SDK review")
    return {"registry": "engine-detection/v1", "declared": declared, "detected": matches,
            "selected": selected, "verified": False, "languages": sorted(languages),
            "sdk_constraints": sdk_requirements, "modules": modules, "native_sources": native, "platform_files": sorted(platforms),
            "framework_hints": snapshot["framework_hints"], "blockers": gaps}
