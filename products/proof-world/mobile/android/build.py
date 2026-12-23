"""Offline, unsigned Proof World intermediate. Run only on an approved private worker."""
import argparse
import hashlib
import json
from pathlib import Path

from factory.runtime.android_package import AndroidSDK
from factory.runtime.android_profile import DIRECT, JAVA, MANIFEST, OUTPUTS, PLAY, manifest, tools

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


class ProofWorldSDK(AndroidSDK):
    def call(self, tool, *args, **kwargs):
        if tool == "aapt2" and args[:1] == ("link",):
            args = (*args, "-A", "assets")
        return super().call(tool, *args, **kwargs)


def verify_engine(target, inventory, expected):
    if target not in OUTPUTS:
        raise ValueError("unknown destination")
    prefix = "base/" if target == PLAY else ""
    assets = {k: v for k, v in inventory.items() if k.endswith("/engine.js")}
    if assets != {prefix + "assets/engine.js": expected}:
        raise ValueError("missing, substituted or misplaced engine")


def build(target, engine, expected, job):
    if engine.is_symlink() or not engine.is_file():
        raise ValueError("expected a regular engine file")
    files = inputs(engine.read_bytes(), expected)
    paths = tools()
    required = ["java", "javac", "android.jar", "aapt2", "d8",
                {PLAY: "bundletool.jar", DIRECT: "zipalign"}[target]]
    missing = [name for name in required if not paths[name]]
    if missing:
        raise SystemExit("BLOCKED: missing " + ", ".join(missing))
    job.mkdir(mode=0o700)
    events = []
    sdk = ProofWorldSDK(job, paths, lambda event, **data: events.append(dict(event=event, **data)))
    (job / "assets").mkdir()
    (job / "assets/engine.js").write_bytes(files["assets/engine.js"])
    sdk.compile(files)
    sdk.package(target)
    members = sdk.inspect_unsigned(target, IDENTITY)
    verify_engine(target, members, expected)
    package = job / OUTPUTS[target]
    record = dict(recipe="proof-world-" + target + "/v1", target=target, identity=IDENTITY,
                  signing="unsigned", qualified=False, inputs={k: sha(v) for k, v in files.items()},
                  tools={k: sha(Path(paths[k]).read_bytes()) for k in required},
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
