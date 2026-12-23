"""Read-only native preflight and optional reconciliation of a pinned synthetic job."""
import argparse
import json
from pathlib import Path
import re

from factory.runtime import android_profile as android, ios_profile as ios
from factory.runtime.acceptance import _hash
from factory.runtime.product_intake import _digest
from factory.runtime.sim_distribution import strict_json
from factory.runtime.toolchains import probe
from tools.programme import review


def _property(path, key):
    """Read bounded SDK metadata; never launch a wrapper or source a release file."""
    try:
        if not path.is_file() or path.stat().st_size > 65536:
            return None
        lines = path.read_text(encoding="utf8").splitlines()
    except (OSError, UnicodeError):
        return None
    versions = [value.strip().strip('"') for line in lines
                for name, sep, value in [line.partition("=")] if sep and name.strip() == key]
    if len(versions) == 1 and re.fullmatch(r"[0-9]+(?:\.[0-9]+){0,3}", versions[0]):
        return versions[0]
    return None


def android_inventory(host):
    paths = android.tools()
    homes = {Path(paths[key]).resolve().parent.parent for key in ("java", "javac") if paths[key]}
    version = _property(homes.pop() / "release", "JAVA_VERSION") if len(homes) == 1 else None
    api = _property(android.SDK.parent / "source.properties", "AndroidVersion.ApiLevel")
    build = _property(android.BUILD / "source.properties", "Pkg.Revision")
    descriptors = android.descriptors()
    if _digest(descriptors) != android.PIN:
        raise ValueError("untrusted Android registry")
    checks = {}
    for target, descriptor in descriptors.items():
        recipe = descriptor["recipe"]
        # Examine the unsigned common-source boundary only. No keystore operations.
        required = set(recipe["requires"]) - {"keytool", "apksigner", "jarsigner"}
        missing = sorted(key for key in required if not paths[key])
        gaps = []
        if host["os"] != "Linux" or not host["disk_1gib"]:
            gaps.append("Linux worker with free disk threshold required")
        if not version or version.split(".")[0] != str(recipe["jdk"]):
            gaps.append("JDK 17 not established")
        if api != "35" or build != recipe["build_tools"]:
            gaps.append("platform 35 and build tools 35.0.0 not established")
        checks[target] = _status(missing, gaps, recipe["output"])
    return {"targets": checks, "jdk": version, "platform": api, "build_tools": build,
            "tools": paths, "gradle": host["tools"]["gradle"],
            "gradle_required": False, "registry_sha256": android.PIN}


def _status(missing, gaps, output):
    return {"missing": missing, "incompatible_or_unverified": gaps, "expected_output": output,
            "prerequisites": "BLOCKED" if missing or gaps else "PRESENT_UNQUALIFIED",
            "worker_approval": "NOT_VERIFIED", "manufacturing": "BLOCKED",
            "artifact_sha256": None, "signing": "NOT_PERFORMED"}


def apple_inventory(host):
    if _digest(ios.REGISTRY) != ios.PIN:
        raise ValueError("untrusted iOS registry")
    candidate = ios.installed_xcode()
    gaps = ["stable release and build identity require independent worker evidence"]
    if not candidate or candidate["developer"] != str(ios.DEVELOPER):
        gaps.append("candidate not established at approved recipe path")
    # A numeric version and a directory name do not prove an Apple release channel.
    requirements = {source: ios.tools(host, source) for source in ios.SOURCES}
    return {"candidate_only": candidate, "selected": None, "registry_sha256": ios.PIN,
            "sdk": ios.REGISTRY["sdk"], "deployment_floor": ios.REGISTRY["minimum_os"],
            "by_source": {source: _status(missing, gaps, ios.EXPORT)
                          for source, missing in requirements.items()}}


def assessment():
    host = probe()
    return {"contract": "native-worker-readiness/v1", "os": host["os"], "arch": host["arch"],
            "disk_1gib": host["disk_1gib"], "android": android_inventory(host),
            "apple": apple_inventory(host), "operational": False,
            "max_native_demonstration": "BLOCKED"}


def prior_run(root, pin):
    """Report prior evidence separately. Never issue a new manufacturing decision."""
    jobs = root / "jobs"
    reviewed = review(root / "records", root / "input", jobs, pin, startup_ms=5000)
    raw = (jobs / "index.json").read_bytes()
    if _hash(raw) != pin:
        raise ValueError("changed index")
    index = strict_json(raw)
    if index.get("synthetic") is not True or index.get("delivery_accepted") is not False:
        raise ValueError("requires synthetic local records")
    for target, row in reviewed["review"]["branches"].items():
        prior = index["branches"][target]
        if row["status"] != prior["status"] or row["status"] == "QUARANTINED":
            raise ValueError("changed or quarantined branch: " + target)
    return {"synthetic": True, "max_native_proof": False, "product": index["product"],
            "execution_sha256": index["execution_sha256"], "index_sha256": pin,
            "review_sha256": reviewed["sha256"], "verdict": reviewed["review"]["manufacturing"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior", nargs=2, metavar=("FIXTURE_ROOT", "INDEX_SHA256"))
    args = parser.parse_args()
    report = assessment()
    if args.prior:
        report["prior_run"] = prior_run(Path(args.prior[0]), args.prior[1])
    print(json.dumps({"assessment": report, "sha256": _digest(report)}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
