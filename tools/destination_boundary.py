"""Shared local synthetic destination permission, audit and acceptance boundary."""

from typing import NamedTuple, Callable
from dataclasses import asdict
from hashlib import sha256
import os
from factory.delivery.contracts import Gate
from factory.runtime.authorization import AuthorizationRequest, check_provider
from factory.runtime import acceptance
from factory.runtime.acceptance import _encode, _hash, _publish
from factory.runtime.local import PRINCIPALS, digest
from factory.runtime.source_snapshot import inspect_source
from tools.bemax_factory_fixture import SyntheticProvider


class Boundary(NamedTuple):
    record: Callable
    permit: Callable
    finish: Callable
    commit: Callable


def open_boundary(root, execution, target, provider, done, profile):
    job = root.name
    pin = execution["sha256"]
    product = execution["plan"]["product"]
    tasks = {t["stage"]: t for t in execution["plan"]["tasks"] if t["target"] in ("shared", target)}
    if type(provider) is not SyntheticProvider:
        raise PermissionError("explicit synthetic provider required")
    fence = provider.acceptance_fence
    generation = fence.generation
    root.mkdir(mode=0o700)
    audit = root / "audit.jsonl"
    head = sha256()
    used = set()

    def record(event, **fields):
        line = _encode(dict(event=event, job=job, plan=pin, target=target, **fields)) + b"\n"
        with audit.open("ab") as stream:
            stream.write(line)
            stream.flush()
            os.fsync(stream.fileno())
        head.update(line)

    def guard():
        plan = execution["plan"]
        if (plan.get("common_source", {}).get("classification") == "CROSS_PLATFORM_SUPPORTED"
                and tasks["prepare"]["id"] in done):
            prepared = inspect_source(root / "prepared")
            actual = {item["path"]: item["sha256"] for item in prepared["files"]}
            if actual != plan["common_source"]["projects"][target]["inventory"]:
                raise ValueError("prepared source changed")
        if fence.generation != generation or digest(audit) != head.hexdigest():
            raise ValueError("authority or audit changed")

    def permit(stage, action):
        task = tasks[stage]
        if not set(task["depends_on"]) <= done:
            raise ValueError("dependency not satisfied")
        principal = PRINCIPALS[action]
        request = AuthorizationRequest(job, product["project_id"], principal, principal, action, str(root))

        class Capture:
            def decide(self, query):
                self.response = provider.decide(query)
                return self.response

        capture = Capture()
        check = check_provider(capture, "synthetic-factory-provider", request)
        fields = asdict(check)
        record("authorization", action=action, task=task["id"], principal=principal,
               resource=str(root), **fields)
        if not check.allowed or check.decision_id in used:
            raise PermissionError(check.reason)
        used.add(check.decision_id)
        guard()
        return fields, capture.response.expires_at, guard

    def finish(stage):
        done.add(tasks[stage]["id"])
        record("checkpoint", task=tasks[stage]["id"])

    def commit(payload, result, refresh):
        tx = acceptance.accept(root, payload, result, fence, generation, refresh, record)
        done.add(tasks["accept"]["id"])
        permit("manifest", "complete")
        if acceptance.reconcile(root) != "MANIFEST_COMMITTED":
            raise ValueError("acceptance incomplete")
        guard()
        record("gate", gate=Gate.PRODUCT_COMPLETE.value, transaction=tx, approved=True,
               scope=profile, manifest_sha256=_hash(payload))
        report = dict(job=job, gate_a=True, local_delivery_ready=True, audit_sha256=head.hexdigest(),
                      gate_b_ext="BLOCKED", gate_b_sim="NOT_EVALUATED", synthetic=True)
        _publish(root / "report.json", _encode(report), guard)
        if acceptance.reconcile(root) != "COMPLETE":
            raise ValueError("inconsistent delivery")

    return Boundary(record, permit, finish, commit)
