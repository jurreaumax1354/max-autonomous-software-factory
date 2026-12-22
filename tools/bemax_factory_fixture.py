"""Bounded stdio fixture for the joint BEEMAX/Factory local contract test."""

from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Thread

from factory.core.models import JobId
from factory.runtime.acceptance import LocalFence
from factory.runtime.authorization import ProviderDecision
from factory.runtime.bemax_interop import FactoryInbox, GrantBinding, Submission
from factory.intelligence.contracts import TaskAssignment
from factory.runtime.icv_inspection import ACTION, ENVIRONMENT, IDENTITY, Inspection, Lease
from factory.runtime.portal_icv import PortalIcvAssignment
from factory.runtime.local import PRINCIPALS, digest
from factory.runtime.sim_distribution import GateBSimDecision
from tools.five_tier_qualification import PRODUCTS, SCAFFOLDS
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
    job: JobId = JOB
    project: str = "queue-planner"

    acceptance_fence: LocalFence = field(default_factory=LocalFence, init=False)
    sequence: int = field(default=0, init=False)

    def __setattr__(self, name, value):
        fence = vars(self).get("acceptance_fence")
        if fence and name in {"revoked", "expired", "denied", "inspect_archive", "job", "project", "root"}:
            with fence.lock:
                fence.generation += 1
                object.__setattr__(self, name, value)
        else:
            object.__setattr__(self, name, value)

    def decide(self, request):
        self.sequence += 1
        now = datetime.now(timezone.utc)
        principals = dict(PRINCIPALS)
        if self.inspect_archive:
            principals[ACTION] = IDENTITY
        allowed_executor = principals.get(request.action, PEER)
        allowed = (request.job_id == self.job and request.project_id == self.project
                   and request.resource == str(self.root / self.job)
                   and request.principal == request.executor == allowed_executor
                   and request.action in {*principals, "submit", "start", "status", "result", "simulate"}
                   and request.action not in self.denied)
        return ProviderDecision(request, "synthetic-factory-provider", f"synthetic:{request.action}:{self.sequence}",
                                f"fixture-evidence:{request.action}", "allow" if allowed else "deny",
                                True, self.revoked, now - timedelta(minutes=5),
                                now + timedelta(minutes=-1 if self.expired else 5), True, 0)


class SyntheticResolver:
    def __init__(self, provider, proposal=None):
        self.binding = GrantBinding(provider.job, Submission.parse(proposal or prepared()).fingerprint(),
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


def fixture_inspection(scope=SCOPE, job=JOB):
    lease = Lease(scope, TaskAssignment(job, "inspect", "archive-inventory", ACTION),
                  ENVIRONMENT, "active", "running", datetime.now(timezone.utc) + timedelta(minutes=5))

    def lookup(identity, assignment):
        if (identity, assignment) == (scope.icv_id, scope.assignment_id):
            return lease
        return None

    return Inspection(scope, lookup)


def chain_request(key, job):
    return {**prepared(), "correlation_id": job, "request_id": f"submit-{job}",
            "idempotency_key": f"once-{job}", "scaffold": key, "tier": SCAFFOLDS[key].tier.value,
            "product_id": key.split("@")[0], "product_name": PRODUCTS[key]}


def serve(root, run_sim):
    enabled = os.getenv("MAX_ICV_FIXTURE") == "1"
    key = os.getenv("MAX_CHAIN_SCAFFOLD")
    cached = None
    if key:
        if not enabled or run_sim is None:
            raise ValueError("full chain requires both fixtures")
        job = JobId(os.environ["MAX_CHAIN_JOB"])
        proposal = chain_request(key, job)
        scope = replace(SCOPE, project_id=proposal["product_id"], workflow_id=f"workflow-{job}",
                        assignment_id=f"assignment-{job}")
        if os.getenv("MAX_CHAIN_CACHE"):
            cached = Path(os.environ["MAX_CHAIN_CACHE"]).read_bytes()
    else:
        job, proposal, scope = JOB, prepared(), SCOPE
    provider = SyntheticProvider(root, inspect_archive=enabled, job=job, project=scope.project_id)
    inbox = FactoryInbox(root, SyntheticResolver(provider, proposal), run_sim, cached_archive=cached,
                         inspection=fixture_inspection(scope, job) if enabled else None)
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
