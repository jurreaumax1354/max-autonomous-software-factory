"""Offline review of the pinned native preflight archive. No worker invocation or grants."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from factory.runtime.acceptance import _hash
from factory.runtime.product_intake import _digest
from factory.runtime.sim_distribution import strict_json
from tools.connection_readiness import PROFILE, review
from tools.mobile_custody import destination_registry

ARCHIVE = "0506ff22933d356671eab9da7a99514272f431c61a4f2003b1a42b0e4e1526c1"
BASE = "168eb66eaf85aa8002d7cbe79b4ca56d25d98926"
REPORTS = {"google-play": "google-play-aab-build-results",
           "android-direct": "android-direct-apk-build-results",
           "ios-app-store": "apple-native-package-build-results"}


def read_archive(raw):
    if _hash(raw) != ARCHIVE:
        raise ValueError("unexpected preflight archive")
    with ZipFile(BytesIO(raw)) as archive:
        files = {name: archive.read(name) for name in archive.namelist()}
    report = strict_json(files["mobile-integrated-worker-qualification.json"])
    if report["result"] != BASE or any(_hash(files[k]) != v for k, v in report["sha256"].items()):
        raise ValueError("wrong lineage or archive member")
    return files


def reconcile(files):
    previous = strict_json(files["registry21.json"])
    inventory = strict_json(files["inventory21.json"])
    if inventory["sha256"] != _digest(inventory["assessment"]):
        raise ValueError("inventory mismatch")
    results = {}
    for target, name in REPORTS.items():
        row = strict_json(files[name + ".json"])
        obs = row["observation"]
        env = row["environment"]
        q = obs["qualification"]
        if (_digest(env) != obs["environment_sha256"] or env["inventory"] != inventory["sha256"]
                or row["log"].encode() != files[target + "21.log"]
                or _hash(row["log"].encode()) != q["log_sha256"]):
            raise ValueError("environment or log mismatch")
        for ref, pin in env["discovery"].items():
            # The archive pin covers final files including post-commit metadata.
            # Observations were issued before that metadata was attached.
            evidence = strict_json(files[ref + ".json"])
            if evidence.pop("lineage") != row["lineage"] or _digest(evidence) != pin:
                raise ValueError("discovery mismatch")
        if (obs["build"] != "BLOCKED" or obs["worker_authenticated"] is not False
                or q["artifact_sha256"] is not None or q["authorization"] is not None
                or previous["targets"][target]["observation_sha256"] != row["sha256"]):
            raise ValueError("unexpected preflight state")
        results[target] = row
    registry = destination_registry(previous, results)
    for target, row in results.items():
        binding = row["observation"]["qualification"]["binding"]
        registry["targets"][target].update(
            access="BLOCKED", worker_id=None, execution_authorized=False,
            recipe_binding_sha256=_digest(binding), source_sha256=binding["source"],
            blockers=["no verified worker assignment", "no native execution grant",
                      "no package inspection", "no authorized runtime evidence"])
    return registry


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    result = reconcile(read_archive(args.archive.read_bytes()))
    result["profile_review"] = review(strict_json(PROFILE.read_bytes()))
    print(json.dumps(result, indent=2, sort_keys=True))
