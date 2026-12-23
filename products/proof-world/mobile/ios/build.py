"""Offline unsigned device build on a preapproved stable Xcode worker only."""
import hashlib
import json
from pathlib import Path
import plistlib
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "ProofWorld.swift"
INFO = dict(CFBundleIdentifier="org.maxfactory.proofworld", CFBundleExecutable="ProofWorld",
            CFBundleName="Proof World", CFBundlePackageType="APPL", CFBundleInfoDictionaryVersion="6.0",
            CFBundleShortVersionString="1.0.0", CFBundleVersion="1", CFBundleSupportedPlatforms=["iPhoneOS"],
            MinimumOSVersion="16.0", UIDeviceFamily=[1], UILaunchScreen={}, LSRequiresIPhoneOS=True)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(app, engine_sha):
    expected = {"ProofWorld", "Info.plist", "engine.js"}
    if app.is_symlink() or {p.name for p in app.iterdir()} != expected:
        raise ValueError("unexpected bundle contents")
    for p in app.iterdir():
        if p.is_symlink() or not p.is_file() or not 0 < p.stat().st_size < 128 * 1024**2:
            raise ValueError("unsafe bundle member")
    if plistlib.loads((app / "Info.plist").read_bytes()) != INFO or sha(app / "engine.js") != engine_sha:
        raise ValueError("identity or engine mismatch")
    binary = app / "ProofWorld"
    with binary.open("rb") as f:
        if not binary.stat().st_mode & 0o111 or f.read(8) != bytes.fromhex("cffaedfe0c000001"):
            raise ValueError("expected arm64 Mach-O executable")
    return {n: sha(app / n) for n in sorted(expected)}


def build(out, engine, expected):
    if engine.is_symlink() or not engine.is_file() or sha(engine) != expected:
        raise ValueError("unverified mobile engine")
    if sys.platform != "darwin" or not out.is_absolute() or out.resolve() != out:
        raise ValueError("requires approved Mac and new absolute private job path")
    inputs = {p.name: sha(p) for p in (SOURCE, Path(__file__))}
    inputs["engine.js"] = expected
    out.mkdir(mode=0o700)
    env = dict(PATH="/usr/bin:/bin", HOME=str(out), TMPDIR=str(out), LC_ALL="C",
               DEVELOPER_DIR="/Applications/Xcode.app/Contents/Developer")

    def run(*args, check=True):
        return subprocess.run(args, cwd=out, env=env, timeout=300, check=check, text=True,
                              stdin=subprocess.DEVNULL, capture_output=True)

    def tool(*args):
        return run("/usr/bin/xcrun", "--sdk", "iphoneos", *args).stdout.strip()

    versions = dict(xcode=run("/usr/bin/xcodebuild", "-version").stdout.strip(),
                    sdk=tool("--show-sdk-version"), compiler=tool("swiftc", "-version"))
    app = out / "ProofWorld.app"
    app.mkdir()
    binary = app / "ProofWorld"
    (app / "Info.plist").write_bytes(plistlib.dumps(INFO))
    (app / "engine.js").write_bytes(engine.read_bytes())
    tool("swiftc", "-swift-version", "5", "-parse-as-library", "-O", "-sdk", tool("--show-sdk-path"),
         "-target", "arm64-apple-ios16.0", "-module-cache-path", str(out / "Modules"),
         "-Xlinker", "-no_adhoc_codesign", "-o", str(binary), str(SOURCE))
    signature = run("/usr/bin/codesign", "-d", str(binary), check=False)
    if signature.returncode != 1 or "code object is not signed at all" not in signature.stderr:
        raise ValueError("unsigned status not proven")
    platform = tool("vtool", "-show-build", str(binary)).split()
    if tool("lipo", "-archs", str(binary)) != "arm64" or platform[platform.index("platform") + 1] != "IOS":
        raise ValueError("wrong architecture or platform")
    if sha(SOURCE) != inputs[SOURCE.name]:
        raise ValueError("Swift source changed")
    evidence = dict(recipe="proof-world-ios-unsigned/v1", toolchain=versions, inputs=inputs,
                    identity=INFO, files=inventory(app, expected), signing="unsigned",
                    installation="BLOCKED", runtime="NOT_TESTED", external_distribution=False)
    (out / "evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("Usage: python3 build.py ENGINE_PATH EXPECTED_SHA256 NEW_JOB")
    if sys.platform != "darwin":
        raise SystemExit("BLOCKED: requires approved macOS with Xcode and iPhoneOS SDK")
    build(Path(sys.argv[3]), Path(sys.argv[1]), sys.argv[2])
