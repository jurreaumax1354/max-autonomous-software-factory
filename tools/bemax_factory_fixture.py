"""Bounded stdio fixture for the joint BEEMAX/Factory local contract test."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Thread

from factory.core.models import JobId
from factory.runtime.authorization import ProviderDecision
from factory.runtime.bemax_interop import FactoryInbox, GrantBinding, Submission
from factory.intelligence.contracts import TaskAssignment
from factory.runtime.icv_inspection import ACTION, ENVIRONMENT, IDENTITY, Inspection, Lease
from factory.runtime.portal_icv import PortalIcvAssignment
from factory.runtime.local import PRINCIPALS, digest
from factory.runtime.sim_distribution import GateBSimDecision
from tools.sim_distribution_exercise import OpenSslFixtureTrust, fixture_keys, invocation, submit, verifier_for

PEER = "synthetic-beemax"
JOB = JobId("synthetic-" + "a" * 32)


def prepared():
    # Fixed fixture independently provisioned on the Factory host before calls.
    return {"version": 1, "request_id": "fixture-submit-v1", "correlation_id": "fixture-correlation-v1",
            "bemax_id": PEER, "product_id": "queue-planner", "product_name": "Queue Planner",
            "product_version": "1", "tier": "micro", "scaffold": "queue-planner@1",
            "target": "local-python", "grant_reference": "synthetic-interop-grant",
            "scope": "local-manufacture-v1", "icv_assignments": [],
            "acceptance_criteria": ["registered-acceptance-vectors", "gate-a"], "idempotency_key": "fixture-1"}


@dataclass
class SyntheticProvider:
    root: Path
    denied: frozenset[str] = frozenset()
    expired: bool = False
    revoked: bool = False
    inspect_archive: bool = False

    def decide(self, request):
        now = datetime.now(timezone.utc)
        principals = dict(PRINCIPALS)
        if self.inspect_archive:
            principals[ACTION] = IDENTITY
        allowed_executor = principals.get(request.action, PEER)
        allowed = (request.job_id == JOB and request.project_id == "queue-planner"
                   and request.resource == str(self.root / JOB)
                   and request.principal == request.executor == allowed_executor
                   and request.action in {*principals, "submit", "start", "status", "result", "simulate"}
                   and request.action not in self.denied)
        return ProviderDecision(request, "synthetic-factory-provider", f"synthetic:{request.action}",
                                f"fixture-evidence:{request.action}", "allow" if allowed else "deny",
                                True, self.revoked, now - timedelta(minutes=5),
                                now + timedelta(minutes=-1 if self.expired else 5), True, 0)


class SyntheticResolver:
    def __init__(self, provider, proposal=None):
        self.binding = GrantBinding(JOB, Submission.parse(proposal or prepared()).fingerprint(),
                                    "synthetic-factory-provider", provider)

    def resolve(self, reference):
        return self.binding if reference == prepared()["grant_reference"] else None


def simulator(key_home):
    values = [os.getenv(name) for name in ("MAX_SIM_TEST_RUNNER", "MAX_SIM_TEST_MODEL")]
    if not all(values):
        return None
    script, model = (Path(value) for value in values)
    private, public = fixture_keys(key_home)

    def run(root, archive):
        verifier = verifier_for(root, archive, OpenSslFixtureTrust(public))
        received = submit(script, model, private, invocation(verifier, "publish"))
        if isinstance(received, GateBSimDecision):
            return received, {}
        body, signature = received
        decision = verifier.evaluate(body, signature)
        evidence = {"sim-receipt.json": body, "sim-receipt.sig": signature,
                    "sim-fixture-public-key.pem": public.read_bytes()}
        for name, payload in evidence.items():
            (root / name).write_bytes(payload)
        return decision, {name: digest(root / name) for name in evidence}

    return run


SCOPE = PortalIcvAssignment("queue-planner", "inspect", "synthetic-workflow", "synthetic-assignment",
                            IDENTITY, "archive-inventory", "synthetic", "inventory-v1")


def fixture_inspection():
    lease = Lease(SCOPE, TaskAssignment(JOB, "inspect", "archive-inventory", ACTION),
                  ENVIRONMENT, "active", "running", datetime.now(timezone.utc) + timedelta(minutes=5))

    def lookup(identity, assignment):
        if (identity, assignment) == (SCOPE.icv_id, SCOPE.assignment_id):
            return lease
        return None

    return Inspection(SCOPE, lookup)


def serve(root, run_sim):
    enabled = os.getenv("MAX_ICV_FIXTURE") == "1"
    provider = SyntheticProvider(root, inspect_archive=enabled)
    inbox = FactoryInbox(root, SyntheticResolver(provider), run_sim,
                         inspection=fixture_inspection() if enabled else None)
    workers = []
    for line in sys.stdin:
        try:
            if len(line) > 65536:
                raise ValueError("fixture request too large")
            msg = json.loads(line)
            mode, request = msg["mode"], msg["request"]
            if mode == "submit":
                reply = inbox.submit(PEER, request)
            elif mode in {"status", "result"}:
                reply = inbox.read(PEER, request["job_id"], request["correlation_id"], result=mode == "result")
            else:
                raise ValueError("unsupported fixture mode")
            print(json.dumps(reply), flush=True)
            if mode == "submit" and reply.get("accepted") and not reply["replayed"]:
                worker = Thread(target=inbox.run_next)
                worker.start()
                workers.append(worker)
        except (TypeError, KeyError, ValueError):
            print('{"version":1,"accepted":false,"reason":"invalid_fixture_request"}', flush=True)
    for worker in workers:
        worker.join()


if __name__ == "__main__":
    with TemporaryDirectory() as keys:
        serve(Path(sys.argv[1]).resolve(strict=True), simulator(Path(keys)))
