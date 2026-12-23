"""Unsigned, local Xcode archive only. No account, provisioning or IPA export."""
import plistlib
import subprocess
from time import monotonic_ns
from xml.parsers.expat import ExpatError
from zipfile import ZipFile, ZipInfo

from factory.runtime.acceptance import _encode, _hash
from factory.runtime.ios_profile import DEVELOPER, EXPORT, XCODE
from factory.runtime.ios_project import PROJECT
from factory.runtime.local import digest

ARCHIVE = "Fixture.xcarchive"
APP = "Products/Applications/Fixture.app"


def prepare(root, files, recipe, config):
    assets = root / "Assets.xcassets"
    icons = assets / "AppIcon.appiconset"
    icons.mkdir(parents=True)
    info = {"info": {"author": "xcode", "version": 1}}
    (assets / "Contents.json").write_bytes(_encode(info))
    image = {"filename": "icon.png", "idiom": "universal", "platform": "ios", "size": "1024x1024"}
    (icons / "Contents.json").write_bytes(_encode({**info, "images": [image]}))
    (icons / "icon.png").write_bytes(files["icon.png"])
    (root / PROJECT).parent.mkdir()
    for name in (PROJECT, recipe):
        (root / name).write_bytes(files[name])
    plist = {"CFBundleIdentifier": config["bundle"], "CFBundleExecutable": "Fixture",
             "CFBundleName": "Fixture", "CFBundlePackageType": "APPL", "CFBundleInfoDictionaryVersion": "6.0",
             "CFBundleShortVersionString": config["version"], "CFBundleVersion": config["build"],
             "UILaunchScreen": {}, "LSRequiresIPhoneOS": True}
    (root / "Info.plist").write_bytes(plistlib.dumps(plist))


def archive(root, config, record):
    root = root.resolve()
    env = {"PATH": "/usr/bin:/bin", "HOME": str(root), "CFFIXED_USER_HOME": str(root),
           "TMPDIR": str(root), "DEVELOPER_DIR": str(DEVELOPER), "LC_ALL": "C"}
    args = [str(XCODE), "-project", "Fixture.xcodeproj", "-scheme", "Fixture",
            "-configuration", "Release", "-destination", "generic/platform=iOS", "-sdk", "iphoneos",
            "-archivePath", str(root / ARCHIVE), "-derivedDataPath", str(root / "DerivedData"),
            "-disableAutomaticPackageResolution", "-skipPackageUpdates", "-jobs", "2",
            "CODE_SIGNING_ALLOWED=NO", "CODE_SIGNING_REQUIRED=NO", "CODE_SIGN_IDENTITY=",
            "PRODUCT_BUNDLE_IDENTIFIER=" + config["bundle"], "archive"]
    start = monotonic_ns()
    result = subprocess.run(args, cwd=root, env=env, timeout=300, stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    record("archive", status=result.returncode, elapsed_ns=monotonic_ns()-start)
    if result.returncode:
        raise ValueError("Xcode archive failed")
    binary = root / ARCHIVE / APP / "Fixture"
    if binary.resolve() != binary or not binary.is_file():
        raise ValueError("missing or redirected executable")
    check = subprocess.run(["/usr/bin/codesign", "-d", str(binary)], cwd=root, env=env,
                           timeout=10, capture_output=True, stdin=subprocess.DEVNULL)
    if check.returncode != 1 or b"code object is not signed at all" not in check.stderr:
        raise ValueError("unsigned state not established")
    return digest(binary)


def inspect(root, config, binary_digest):
    base = root / ARCHIVE
    if base.is_symlink() or not base.is_dir():
        raise ValueError("missing archive")
    files = {}
    total = 0
    for path in sorted(base.rglob("*")):
        if path.is_symlink() or path.name in ("_CodeSignature", "embedded.mobileprovision"):
            raise ValueError("unexpected link or signing material")
        if path.is_dir():
            continue
        name = path.relative_to(base).as_posix()
        total += path.stat().st_size
        if (not path.is_file() or not path.stat().st_size or total > 128 * 1024**2 or len(files) >= 512
                or "\\" in name or (name != "Info.plist" and not name.startswith(("dSYMs/", APP + "/")))
                or name.lower().endswith((".p12", ".pem", ".mobileprovision", ".key"))):
            raise ValueError("unexpected archive contents")
        files[name] = digest(path)
    if files.get(APP+"/Fixture") != binary_digest or APP+"/Assets.car" not in files:
        raise ValueError("missing assets or changed binary")
    with (base / APP / "Fixture").open("rb") as stream:
        if not (base / APP / "Fixture").stat().st_mode & 0o111 or stream.read(8) != b"\xcf\xfa\xed\xfe\x0c\x00\x00\x01":
            raise ValueError("expected arm64 Mach-O")
    try:
        top = plistlib.loads((base / "Info.plist").read_bytes())
        app = plistlib.loads((base / APP / "Info.plist").read_bytes())
    except (plistlib.InvalidFileException, ValueError, ExpatError) as exc:
        raise ValueError("invalid archive plist") from exc
    props = top.get("ApplicationProperties") if isinstance(top, dict) else None
    common = {"CFBundleIdentifier": config["bundle"], "CFBundleVersion": config["build"],
              "CFBundleShortVersionString": config["version"]}
    expected = {**common, "CFBundleExecutable": "Fixture", "CFBundlePackageType": "APPL",
                "MinimumOSVersion": config["minimum_os"], "UIDeviceFamily": [1],
                "CFBundleSupportedPlatforms": ["iPhoneOS"]}
    if (not isinstance(props, dict) or not isinstance(app, dict)
            or props.get("ApplicationPath") != "Applications/Fixture.app"
            or any(props.get(k) != v for k, v in common.items())
            or any(app.get(k) != v for k, v in expected.items())
            or not isinstance(app.get("UILaunchScreen"), dict)):
        raise ValueError("archive metadata mismatch")
    return files


def export(root, files):
    """Preserve executable mode and normalize ZIP timestamps, not Xcode build bytes."""
    with ZipFile(root / EXPORT, "x") as package:
        for name in files:
            path = root / ARCHIVE / name
            entry = ZipInfo(ARCHIVE + "/" + name)
            entry.external_attr = path.stat().st_mode << 16
            package.writestr(entry, path.read_bytes())


def verify_export(root, files):
    expected = {ARCHIVE + "/" + key: value for key, value in files.items()}
    path = root / EXPORT
    before = digest(path)
    with ZipFile(path) as package:
        if package.namelist() != list(expected):
            raise ValueError("archive inventory mismatch")
        for entry in package.infolist():
            if (entry.compress_type or entry.file_size > 128 * 1024**2
                    or entry.external_attr >> 16 != (root / entry.filename).stat().st_mode
                    or _hash(package.read(entry)) != expected[entry.filename]):
                raise ValueError("changed export")
    if before != digest(path):
        raise ValueError("export changed during validation")
    return before
