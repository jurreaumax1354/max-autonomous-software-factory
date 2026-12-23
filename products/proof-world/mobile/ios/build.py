"""Offline unsigned device build on a preapproved stable Xcode worker only."""
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import struct
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "ProofWorld.swift"
INFO = dict(CFBundleIdentifier="org.maxfactory.proofworld", CFBundleExecutable="ProofWorld",
            CFBundleName="Proof World", CFBundlePackageType="APPL", CFBundleInfoDictionaryVersion="6.0",
            CFBundleShortVersionString="1.0.0", CFBundleVersion="1", CFBundleSupportedPlatforms=["iPhoneOS"],
            MinimumOSVersion="16.0", UIDeviceFamily=[1], UILaunchScreen={}, LSRequiresIPhoneOS=True)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def validate_toolchain(versions, approved_build):
    # Approval comes from the worker owner, never inferred from an app name.
    match = re.fullmatch(r"Xcode (\d+)(?:\.\d+)*\nBuild version ([A-Za-z0-9]+)", versions["xcode"])
    if not match or int(match[1]) < 14 or match[2] != approved_build:
        raise ValueError("requires approved stable Xcode build and PROOF_WORLD_XCODE_BUILD pin")
    sdk = re.fullmatch(r"(\d+)\.\d+(?:\.\d+)?", versions["sdk"])
    if not sdk or int(sdk[1]) < 16:
        raise ValueError("iPhoneOS SDK too old or unknown")
    swift = re.search(r"Apple Swift version (\d+)\.(\d+)", versions["compiler"])
    if not swift or tuple(map(int, swift.groups())) < (5, 7):
        raise ValueError("requires Apple Swift 5.7 or newer")


def validate_device(archs, build):
    fields = re.findall(r"^\s*(platform|minos)\s+(\S+)\s*$", build, re.MULTILINE)
    if (archs != "arm64" or len(fields) != 2 or dict(fields).get("platform") != "IOS"
            or dict(fields).get("minos") not in ("16.0", "16.0.0")):
        raise ValueError("wrong architecture, platform or deployment target")


def inventory(app, engine_sha):
    expected = {"ProofWorld", "Info.plist", "engine.js"}
    if app.is_symlink() or {p.name for p in app.iterdir()} != expected:
        raise ValueError("unexpected bundle contents")
    for p in app.iterdir():
        if p.is_symlink() or not p.is_file() or not 0 < p.stat().st_size < 128 * 1024**2:
            raise ValueError("unsafe bundle member")
    if (app / "Info.plist").read_bytes() != plistlib.dumps(INFO) or sha(app / "engine.js") != engine_sha:
        raise ValueError("identity or engine mismatch")
    binary = app / "ProofWorld"
    with binary.open("rb") as f:
        header = f.read(32)
        if len(header) != 32 or not binary.stat().st_mode & 0o111:
            raise ValueError("incomplete Mach-O executable")
        magic, cpu, _, kind, count, size, _, _ = struct.unpack("<8I", header)
        if ((magic, cpu, kind) != (0xFEEDFACF, 0x0100000C, 2)
                or not 0 < count * 8 <= size < binary.stat().st_size - 32):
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
    validate_toolchain(versions, os.environ.get("PROOF_WORLD_XCODE_BUILD"))
    sdk = Path(tool("--show-sdk-path")).resolve(strict=True)
    developer = Path(env["DEVELOPER_DIR"])
    if not sdk.is_relative_to(developer / "Platforms/iPhoneOS.platform/Developer/SDKs"):
        raise ValueError("unapproved SDK location")
    versions["sdk_path"] = str(sdk)
    versions["tool_sha256"] = {}
    for name in ("swiftc", "lipo", "vtool"):
        path = Path(tool("--find", name)).resolve(strict=True)
        if not path.is_relative_to(developer):
            raise ValueError("unexpected Xcode tool location")
        versions["tool_sha256"][name] = sha(path)
    app = out / "ProofWorld.app"
    app.mkdir()
    binary = app / "ProofWorld"
    (app / "Info.plist").write_bytes(plistlib.dumps(INFO))
    (app / "engine.js").write_bytes(engine.read_bytes())
    tool("swiftc", "-swift-version", "5", "-parse-as-library", "-O", "-sdk", str(sdk),
         "-target", "arm64-apple-ios16.0", "-module-cache-path", str(out / "Modules"),
         "-Xlinker", "-no_adhoc_codesign", "-o", str(binary), str(SOURCE))
    signature = run("/usr/bin/codesign", "-d", str(binary), check=False)
    if signature.returncode != 1 or "code object is not signed at all" not in signature.stderr:
        raise ValueError("unsigned status not proven")
    validate_device(tool("lipo", "-archs", str(binary)), tool("vtool", "-show-build", str(binary)))
    if sha(SOURCE) != inputs[SOURCE.name]:
        raise ValueError("Swift source changed")
    evidence = dict(recipe="proof-world-ios-unsigned/v1", toolchain=versions, inputs=inputs,
                    identity=INFO, files=inventory(app, expected), signing="unsigned",
                    installation="BLOCKED", runtime="NOT_TESTED", external_distribution=False,
                    ipa={"status": "BLOCKED", "reason": "requires separately authorized signed archive export"})
    staged = out / ".evidence.tmp"
    staged.write_text(json.dumps(evidence, indent=2, sort_keys=True))
    staged.replace(out / "evidence.json")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("Usage: python3 build.py ENGINE_PATH EXPECTED_SHA256 NEW_JOB")
    if sys.platform != "darwin":
        raise SystemExit("BLOCKED: requires approved macOS with Xcode and iPhoneOS SDK")
    build(Path(sys.argv[3]), Path(sys.argv[1]), sys.argv[2])
