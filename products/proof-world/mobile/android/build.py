"""Offline, unsigned Proof World intermediate. Run only on an approved private worker."""
import argparse
import hashlib
import json
import platform
import shutil
import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED

if __name__ == "__main__":
    # Direct driver with PYTHONPATH=src also needs the repository's tools package.
    sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from factory.runtime.android_package import AndroidSDK
from factory.runtime.android_profile import DIRECT, JAVA, MANIFEST, OUTPUTS, PLAY, manifest
from tools.native_workers import android_inventory

APP = "org.maxfactory.proofworld"
IDENTITY = dict(application_id=APP, version_code=1, version_name="1.0.0")
STRINGS = "app/src/main/res/values/strings.xml"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inputs(engine, expected):
    if not engine or sha(engine) != expected:
        raise ValueError("wrong engine digest")
    return {
        JAVA: Path(__file__).with_name("MainActivity.java").read_bytes(),
        MANIFEST: manifest(APP, "1.0.0", 1),
        STRINGS: b'<resources><string name="app_name">Proof World</string></resources>',
        "assets/engine.js": engine,
    }


def normalize_intermediate(path):
    """Remove host timestamps from trusted, private build outputs before alignment/bundling."""
    tmp = path.with_suffix(".normalized")
    with ZipFile(path) as source, ZipFile(tmp, "x") as dest:
        if len(set(source.namelist())) != len(source.namelist()):
            raise ValueError("duplicate intermediate member")
        for name in sorted(source.namelist()):
            method = ZIP_STORED if name == "resources.arsc" else source.getinfo(name).compress_type
            dest.writestr(ZipInfo(name), source.read(name), compress_type=method)
    tmp.replace(path)


class ProofWorldSDK(AndroidSDK):
    def bundle(self, *args):
        if args[0] == "build-bundle":
            normalize_intermediate(self.root / "base.zip")
        return super().bundle(*args)

    def call(self, tool, *args, **kwargs):
        if tool == "aapt2" and args[:1] == ("link",):
            args = (*args, "-A", "assets")
        if tool == "zipalign" and args[0] == "-f":
            normalize_intermediate(self.root / "linked.zip")
        return super().call(tool, *args, **kwargs)


def verify_engine(target, inventory, expected):
    if target not in OUTPUTS:
        raise ValueError("unknown destination")
    prefix = "base/" if target == PLAY else ""
    assets = {k: v for k, v in inventory.items() if k.split("/")[-1] == "engine.js"}
    if assets != {prefix + "assets/engine.js": expected}:
        raise ValueError("missing, substituted or misplaced engine")


def build(target, engine, expected, job):
    if engine.is_symlink() or not engine.is_file():
        raise ValueError("expected a regular engine file")
    files = inputs(engine.read_bytes(), expected)
    host = {"os": platform.system(), "tools": {"gradle": {"status": "NOT_PROBED"}},
            "disk_1gib": shutil.disk_usage(job.parent).free >= 2**30}
    inventory = android_inventory(host)
    check = inventory["targets"][target]
    if check["prerequisites"] != "PRESENT_UNQUALIFIED":
        raise SystemExit("BLOCKED: " + ", ".join(check["missing"] + check["incompatible_or_unverified"]))
    paths = inventory["tools"]
    paths["d8.jar"] = str(Path(paths["d8"]).parent / "lib/d8.jar")
    required = ["java", "javac", "android.jar", "aapt2", "d8", "d8.jar",
                {PLAY: "bundletool.jar", DIRECT: "zipalign"}[target]]
    if not Path(paths["d8.jar"]).is_file():
        raise SystemExit("BLOCKED: missing d8.jar")

    def fingerprints():
        return {k: sha(Path(paths[k]).read_bytes()) for k in required}

    before = fingerprints()
    adapter = sha(Path(__file__).read_bytes())
    job.mkdir(mode=0o700)
    events = []
    sdk = ProofWorldSDK(job, paths, lambda event, **data: events.append(dict(event=event, **data)))
    sdk.env["TZ"] = "UTC"
    versions = {k: inventory[k] for k in ("jdk", "platform", "build_tools")}
    versions["aapt2"] = sdk.call("aapt2", "version").decode().strip()
    versions["d8"] = sdk.call("d8", "--version").decode().strip()
    if target == PLAY:
        versions["bundletool"] = sdk.bundle("version").decode().strip()
        if versions["bundletool"] != "1.18.2":
            raise ValueError("requires reviewed bundletool 1.18.2")
    if not all(versions.values()):
        raise ValueError("unverified build-tool version")
    (job / "assets").mkdir()
    (job / "assets/engine.js").write_bytes(files["assets/engine.js"])
    sdk.compile(files)
    sdk.package(target)
    members = sdk.inspect_unsigned(target, IDENTITY)
    verify_engine(target, members, expected)
    package = job / OUTPUTS[target]
    if before != fingerprints() or sha(Path(__file__).read_bytes()) != adapter:
        raise ValueError("toolchain changed during build")
    if target == DIRECT:
        with ZipFile(package) as archive:
            if archive.getinfo("resources.arsc").compress_type != ZIP_STORED:
                raise ValueError("compressed Android resource table")
    record = dict(recipe="proof-world-" + target + "/v1", target=target, identity=IDENTITY,
                  signing="unsigned", qualified=False, inputs={k: sha(v) for k, v in files.items()},
                  tools=before, versions=versions, adapter_sha256=adapter,
                  events=events, members=members, artifact=package.name, sha256=sha(package.read_bytes()))
    (job / "inspection.json").write_text(json.dumps(record, indent=2, sort_keys=True))
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=OUTPUTS)
    parser.add_argument("engine", type=Path)
    parser.add_argument("expected", help="SHA-256 from independently verified source export")
    parser.add_argument("job", type=Path, help="fresh path under a private worker root")
    print(json.dumps(build(**vars(parser.parse_args())), sort_keys=True))
