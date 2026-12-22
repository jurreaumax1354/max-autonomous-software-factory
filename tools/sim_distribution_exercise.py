"""Run a non-networked, independently signed MAX-SIM fixture against Factory packages."""

import argparse
import base64
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from factory.runtime.destination_verification import DestinationPolicy
from factory.runtime.distribution import DistributionScope, DistributionStatus
from factory.runtime.local import digest
from factory.runtime.sim_distribution import GateBSimDecision, GateBSimVerifier, SimResult


class OpenSslFixtureTrust:
    """Verify a pinned local test public key; no access to the signing key."""

    def __init__(self, key):
        self.key = key

    def authentic(self, body, signature):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "body").write_bytes(body)
            (root / "signature").write_bytes(signature)
            return subprocess.run(
                ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(self.key),
                 "-rawin", "-in", str(root / "body"), "-sigfile", str(root / "signature")],
                capture_output=True, timeout=5, check=False,
            ).returncode == 0


def fixture_keys(directory):
    private, public = directory / "private.pem", directory / "public.pem"
    subprocess.run(["openssl", "genpkey", "-algorithm", "ED25519", "-out", str(private)],
                   check=True, capture_output=True, timeout=5)
    subprocess.run(["openssl", "pkey", "-in", str(private), "-pubout", "-out", str(public)],
                   check=True, capture_output=True, timeout=5)
    return private, public


def verifier_for(workspace, name, trust, *, target=None, product=None, version=None):
    manifest = json.loads((workspace / "manifest.json").read_text())
    scope = DistributionScope(
        manifest["job"], product or manifest["project"], version or manifest["version"],
        digest(workspace / name), target or manifest["target"], "local-v1",
        "max-sim:local-distribution", digest(workspace / name),
    )
    policy = DestinationPolicy(scope.destination, scope.platform, scope.profile_version,
                               "sim-fixture-worker", "local-synthetic-policy@1",
                               DistributionStatus.PUBLISHED, timedelta(minutes=1))
    return GateBSimVerifier(workspace, name, scope, "factory-fixture", policy, trust)


def invocation(verifier, scenario):
    root = verifier.workspace
    manifest = (root / "manifest.json").read_text()
    files = json.loads(manifest)["sha256"]
    request = {**asdict(verifier.attempt), "manifest": manifest,
               "files": {name: base64.b64encode((root / name).read_bytes()).decode() for name in files}}
    now = datetime.now(timezone.utc)
    grant = {"fixture": True, "maxSpendUSD": 0, "localOnly": True, "scope": request["scope"],
             "challenge": request["challenge"], "scenario": scenario, "factoryId": request["factory_id"],
             "manifest": request["manifest_sha256"], "artifact": request["artifact_name"],
             "start": now.isoformat(), "end": (now + timedelta(minutes=1)).isoformat()}
    return {"request": request, "grant": grant, "scenario": scenario}


def submit(script, model, key, payload, *, timeout=8):
    try:
        response = subprocess.run(["node", str(script), str(model), str(key)],
                                  input=json.dumps(payload), capture_output=True, text=True,
                                  check=True, timeout=timeout)
        envelope = json.loads(response.stdout)
        return base64.b64decode(envelope["body"], validate=True), base64.b64decode(
            envelope["signature"], validate=True)
    except subprocess.TimeoutExpired:
        return GateBSimDecision(SimResult.BLOCKED, "submission_timeout")
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError):
        return GateBSimDecision(SimResult.BLOCKED, "simulation_receipt_unavailable")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("qualification", "script", "model", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    report = json.loads(args.qualification.read_text())
    args.output.mkdir(exist_ok=False)
    with TemporaryDirectory() as temp:
        private, public = fixture_keys(Path(temp))
        (args.output / "fixture-public-key.pem").write_bytes(public.read_bytes())
        results = []
        for tier in report["tiers"]:
            artifact = args.qualification.parent / tier["artifact"]["path"]
            verifier = verifier_for(artifact.parent, artifact.name, OpenSslFixtureTrust(public))
            if (verifier.attempt.scope.package_sha256 != tier["artifact"]["sha256"]
                    or not tier["gate_a"] or tier["gate_b"]):
                raise ValueError("original five-tier artifact evidence does not match")
            response = submit(args.script, args.model, private, invocation(verifier, "publish"))
            if isinstance(response, GateBSimDecision):
                raise RuntimeError(response.reason)
            body, signature = response
            decision = verifier.evaluate(body, signature)
            if decision.result is not SimResult.PASSED:
                raise RuntimeError(decision.reason)
            evidence = args.output / f"{tier['tier']}.receipt.json"
            evidence.write_bytes(body)
            evidence.with_suffix(".sig").write_bytes(signature)
            results.append({"product": tier["product"], **asdict(verifier.attempt), **asdict(decision),
                            "receipt": evidence.name, "receipt_sha256": digest(evidence),
                            "gate_b_ext": "BLOCKED"})
        (args.output / "results.json").write_text(json.dumps({
            "evidence_owner": "MAX-SIM Portal local model via synthetic harness",
            "operational_authorization_verified": False, "products": results,
        }, indent=2) + "\n")


if __name__ == "__main__":
    main()
