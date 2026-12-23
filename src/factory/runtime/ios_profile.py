"""U05 narrow synthetic archive profile over the unmodified U02 plan."""
from enum import StrEnum
import os
import plistlib
from pathlib import Path
import re
import struct
import zlib

from factory.runtime.acceptance import _hash
from factory.runtime.ios_project import PROJECT, SOURCES, project
from factory.runtime.product_intake import _digest
from factory.runtime.sim_distribution import strict_json

TARGET = "ios-app-store"
PROFILE = "ios-unsigned-archive/v1"
EXPORT = "Fixture.xcarchive.zip"
DEVELOPER = Path("/Applications/Xcode.app/Contents/Developer")
XCODE = DEVELOPER / "usr/bin/xcodebuild"
REGISTRY = {
    "profile": PROFILE, "adapter": TARGET, "export": EXPORT,
    "recipes": {name: {"source": _hash(raw), "project": _hash(project(name))}
                for name, raw in SOURCES.items()},
    "blocked": {"flutter": "Flutter SDK and plugin closure", "react-native": "native and JS closure",
                "unity": "Unity editor and export closure"},
    "minimum_os": "16.0", "host": "Darwin", "sdk": "iphoneos", "signing": "unsigned",
}
PIN = "ff12b5d5cf5c03d692575e920322eea7e184873d326cc44d5486a9050e886ea4"


class Signing(StrEnum):
    UNSIGNED = "unsigned"
    SIMULATOR = "simulator/debug"
    TEST = "test-signed"
    DEVELOPMENT = "development-signed"
    DISTRIBUTION = "distribution-signed"


def inspect_icon(data):
    """Allow one bounded RGB PNG encoding, with CRC and full scanline checks."""
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("invalid PNG")
    pos = 8
    for expected in (b"IHDR", b"IDAT", b"IEND"):
        length = int.from_bytes(data[pos:pos+4], "big")
        tag = data[pos+4:pos+8]
        chunk = data[pos+8:pos+8+length]
        pos += 12 + length
        if (pos > len(data) or tag != expected or
                zlib.crc32(tag + chunk) != int.from_bytes(data[pos-4:pos], "big")):
            raise ValueError("invalid PNG chunk")
        if tag == b"IHDR" and chunk != struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0):
            raise ValueError("requires 1024 RGB icon")
        if tag == b"IDAT":
            inflater = zlib.decompressobj()
            try:
                pixels = inflater.decompress(chunk, 3073 * 1024 + 1)
            except zlib.error as exc:
                raise ValueError("invalid icon compression") from exc
            if (len(pixels) != 3073 * 1024 or not inflater.eof or inflater.unused_data
                    or max(pixels[::3073]) > 4):
                raise ValueError("invalid icon pixels")
    if pos != len(data) or length:
        raise ValueError("unexpected icon data")
    return _hash(data)


def metadata(files, version):
    config = strict_json(files["ios.json"])
    fixed = {"minimum_os": "16.0", "family": "iphone", "launch": "UILaunchScreen",
             "entitlements": [], "capabilities": [], "export": EXPORT, "signing": Signing.UNSIGNED,
             "privacy": "owner-review-required"}
    if (not isinstance(config, dict) or set(config) != fixed.keys() | {"bundle", "version", "build"}
            or any(config[k] != v for k, v in fixed.items())):
        raise ValueError("invalid iOS scope, declarations, signing or export")
    if (not isinstance(config["bundle"], str)
            or not re.fullmatch(r"org\.example\.[a-z][a-z0-9]{0,47}", config["bundle"])
            or version != config["version"] or not re.fullmatch(r"\d{1,3}\.\d{1,3}\.\d{1,3}", version, re.ASCII)
            or not isinstance(config["build"], str) or not re.fullmatch("[1-9][0-9]{0,3}", config["build"])):
        raise ValueError("invalid application identity")
    return config


def installed_xcode(applications=Path("/Applications")):
    """Newest numeric release candidate with a device SDK for this deployment floor.

    Discovery does not authorize running an alternative installation.
    """
    candidates = []
    for app in sorted(applications.glob("Xcode*.app")):
        if app.is_symlink() or not re.fullmatch(r"Xcode(?:[-_ ]?[0-9.]+)?\.app", app.name):
            continue
        developer = app / "Contents/Developer"
        sdk = developer / "Platforms/iPhoneOS.platform/Developer/SDKs/iPhoneOS.sdk"
        try:
            info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
            version = info["CFBundleShortVersionString"]
            settings = plistlib.loads((sdk / "SDKSettings.plist").read_bytes())
            sdk_version = settings["Version"]
            if (info["CFBundleIdentifier"] != "com.apple.dt.Xcode"
                    or not all(re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{1,3}){0,2}", value)
                               for value in (version, sdk_version))
                    or int(sdk_version.split(".")[0]) < 16
                    or not os.access(developer / "usr/bin/xcodebuild", os.X_OK)):
                continue
            candidates.append((tuple(map(int, version.split("."))), str(developer), version, sdk_version))
        except (KeyError, OSError, ValueError, TypeError, plistlib.InvalidFileException):
            continue
    if candidates:
        _, path, version, sdk_version = max(candidates)
        return {"developer": path, "version": version, "sdk": sdk_version, "stability_verified": False}
    return None


def tools(host, source):
    missing = []
    if host["os"] != "Darwin":
        missing.append("requires macOS")
    if not host["disk_1gib"]:
        missing.append("disk threshold")
    compiler = "swiftc" if source == "Fixture.swift" else "clang"
    for path in (XCODE, DEVELOPER / "Toolchains/XcodeDefault.xctoolchain/usr/bin" / compiler,
                 DEVELOPER / "usr/bin/actool", Path("/usr/bin/codesign")):
        if not path.is_file() or not os.access(path, os.X_OK):
            missing.append("missing " + path.name)
    if not (DEVELOPER / "Platforms/iPhoneOS.platform/Developer/SDKs/iPhoneOS.sdk").is_dir():
        missing.append("missing iPhoneOS SDK")
    return missing


def counter_source(name, label):
    """Extend only the reviewed UIKit app delegate with a bounded control."""
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9 ]{0,31}", label):
        raise ValueError("invalid counter label")
    if name == "Fixture.swift":
        insert = f"""let button = UIButton(type: .system)
        button.frame = w.bounds
        button.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        button.setTitleColor(.white, for: .normal)
        button.setTitle("{label}", for: .normal)
        button.addTarget(self, action: #selector(tap(_:)), for: .touchUpInside)
        w.rootViewController?.view.addSubview(button)
        window = w"""
        return SOURCES[name].replace(b"window = w", insert.encode()).replace(
            b"var window:", b"""var count = 0
    @objc func tap(_ button: UIButton) {
        count += 1
        button.setTitle(String(count), for: .normal)
    }
    var window:""")
    insert = f"""UIButton *button = [UIButton buttonWithType:UIButtonTypeSystem];
    button.frame = self.window.bounds;
    button.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleHeight;
    [button setTitleColor:UIColor.whiteColor forState:UIControlStateNormal];
    [button setTitle:@"{label}" forState:UIControlStateNormal];
    [button addTarget:self action:@selector(tap:) forControlEvents:UIControlEventTouchUpInside];
    [self.window.rootViewController.view addSubview:button];
    [self.window makeKeyAndVisible];"""
    return SOURCES[name].replace(b"[self.window makeKeyAndVisible];", insert.encode()).replace(
        b"@implementation App", b"""@implementation App { long count; }
- (void)tap:(UIButton *)button {
    [button setTitle:[NSString stringWithFormat:@"%ld", ++count] forState:UIControlStateNormal];
}""")


def resolve(request, snapshot, files, engine, host, *, counter_label=None):
    if _digest(REGISTRY) != PIN:
        raise ValueError("changed iOS registry")
    if request["targets"] != [TARGET] or request["rights_reference"] != "fixture-only":
        raise ValueError("requires synthetic Apple scope")
    families = [item["family"] for item in engine["detected"]]
    if any("react-native" in group for group in snapshot["dependencies"].values()):
        families.append("react-native")
    source = next((key for key in SOURCES if key in files), None)
    blockers = []
    if families != ["ios"] or set(engine["blockers"]) - {"native modules require SDK review"}:
        blockers.append("unsupported, conflicting or incomplete engine")
    for name in families:
        if name in REGISTRY["blocked"]:
            blockers.append(REGISTRY["blocked"][name])
    if (not source or set(files) != {PROJECT, source, "ios.json", "icon.png"}
            or files[source] != (counter_source(source, counter_label) if counter_label else SOURCES[source])
            or files[PROJECT] != project(source)):
        blockers.append("unreviewed source, dependency, project or workspace")
    if any(request.get(k) for k in ("permissions", "capabilities", "network", "backend", "third_party")):
        blockers.append("unapproved resource or dependency declarations")
    return {TARGET: {"profile": PROFILE, "registry": PIN, "adapter": TARGET,
            "detected": families, "declared": engine["declared"], "dependencies_verified": not blockers,
            "recipe": source if not blockers else None, "blockers": blockers,
            "installed_candidate": installed_xcode(), "tool_gaps": tools(host, source)}}
