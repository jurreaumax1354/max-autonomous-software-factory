"""Local v1 Factory inbox and governed readback for BEEMAX tool calls."""

from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
import json
import logging
from pathlib import Path
import re
from threading import Lock
from typing import Callable, Protocol

from factory.core.models import JobId, ProductionTier, Project, ProjectId
from factory.quality.contracts import RepairPolicy
from factory.runtime.authorization import AuthorizationProviderV1, AuthorizationRequest, check_provider
from factory.runtime.icv_inspection import Inspection
from factory.runtime.acceptance import reconcile
from factory.runtime.local import (
    Blocked, DELIVERY_SUPPORT, LocalFactory, Objective, check_package, digest,
)
from factory.runtime.scaffolds import PROGRAMS
from factory.runtime.sim_distribution import GateBSimDecision, SimResult

_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9:_.@/-]{0,127}")
_SCOPE = "local-manufacture-v1"
_CRITERIA = ("registered-acceptance-vectors", "gate-a")


@dataclass(frozen=True)
class Submission:
    version: int
    request_id: str
    correlation_id: str
    bemax_id: str
    product_id: str
    product_name: str
    product_version: str
    tier: str
    scaffold: str
    target: str
    grant_reference: str
    scope: str
    icv_assignments: tuple[str, ...]
    acceptance_criteria: tuple[str, ...]
    idempotency_key: str

    @classmethod
    def parse(cls, document: dict):
        if type(document) is not dict:
            raise ValueError("invalid submission envelope")
        data = dict(document)
        for key in ("icv_assignments", "acceptance_criteria"):
            if not isinstance(data.get(key), list):
                raise ValueError("invalid job constraints")
            data[key] = tuple(data[key])
        request = cls(**data)
        if (type(request.version) is not int or request.version != 1
                or not all(isinstance(value, str) and _TOKEN.fullmatch(value) for key, value in data.items()
                           if key not in {"version", "product_name", "icv_assignments", "acceptance_criteria"})
                or not isinstance(request.product_name, str) or not 1 <= len(request.product_name.strip()) <= 160
                or not request.product_name.isprintable()
                or request.product_version != "1" or request.scope != _SCOPE
                or request.icv_assignments or request.acceptance_criteria != _CRITERIA):
            raise ValueError("unsupported request or execution scope")
        ProductionTier(request.tier)
        return request

    def fingerprint(self):
        return sha256(json.dumps(asdict(self), sort_keys=True, separators=(",", ":")).encode()).hexdigest()

    def objective(self):
        return Objective(Project(ProjectId(self.product_id), self.product_name, ProductionTier(self.tier)),
                         self.scaffold, self.target)


@dataclass(frozen=True)
class GrantBinding:
    """Trusted resolver output; never constructed from BEEMAX's submission."""

    job_id: JobId
    request_sha256: str
    provider_id: str
    provider: AuthorizationProviderV1


class GrantResolver(Protocol):
    def resolve(self, grant_reference: str) -> GrantBinding | None:
        """Resolve current owner-scoped grant and provider, or fail closed."""


def _now():
    return datetime.now(timezone.utc).isoformat()


@dataclass
class JobRecord:
    request: Submission
    job_id: JobId
    accepted_at: str
    decision_id: str
    state: str = "accepted"
    completed_at: str | None = None
    reason: str | None = None
    report_sha256: str | None = None
    audit_sha256: str | None = None
    sim: dict | None = None


def _failure(reason):
    return {"version": 1, "accepted": False, "reason": reason}


class FactoryInbox:
    """Process-local contract host. Workers are internal; the client cannot dispatch a handler."""

    def __init__(self, root: Path, resolver: GrantResolver,
                 run_sim: Callable[[Path, str], tuple[GateBSimDecision, dict[str, str]]] | None = None,
                 *, inspection: Inspection | None = None, cached_archive: bytes | None = None):
        self.cached_archive = cached_archive
        self.inspection = inspection
        self.root = root.resolve(strict=True)
        self.resolver = resolver
        self.run_sim = run_sim
        self.jobs: dict[str, JobRecord] = {}
        self.keys: set[tuple[str, str, str]] = set()
        self.lock = Lock()

    def _authorize(self, r, peer, job, action):
        if peer != r.bemax_id:
            return None, None
        try:
            grant = self.resolver.resolve(r.grant_reference)
            if (type(grant) is not GrantBinding or grant.request_sha256 != r.fingerprint()
                    or not re.fullmatch(r"synthetic-[0-9a-f]{32}", grant.job_id)
                    or (job is not None and grant.job_id != job)):
                return None, None
            request = AuthorizationRequest(grant.job_id, ProjectId(r.product_id), peer, peer,
                                           action, str(self.root / grant.job_id))
            checked = check_provider(grant.provider, grant.provider_id, request)
            return (grant, checked) if checked.allowed else (None, None)
        except Exception:
            return None, None

    def _view(self, job):
        r = job.request
        return {"version": 1, "accepted": True, "request_id": r.request_id,
                "correlation_id": r.correlation_id, "job_id": job.job_id, "state": job.state,
                "reason": job.reason, "product_id": r.product_id, "product_version": r.product_version,
                "tier": r.tier, "target": r.target,
                "accepted_at": job.accepted_at, "completed_at": job.completed_at,
                "submission_decision_id": job.decision_id, "gate_b_ext": "BLOCKED"}

    def _reject(self, peer, operation, reference, reason):
        logging.getLogger(__name__).warning("Factory rejected %s peer=%.128r reference=%.128r reason=%s",
                                            operation, peer, reference, reason)
        return _failure(reason)

    def submit(self, peer: str, payload: dict):
        reference = payload.get("request_id") if type(payload) is dict else None
        try:
            r = Submission.parse(payload)
            grant, checked = self._authorize(r, peer, None, "submit")
            if grant is None:
                return self._reject(peer, "submit", reference, "submission_not_authorized")
            LocalFactory(None, RepairPolicy(0), provider=grant.provider, provider_id=grant.provider_id).plan(
                r.objective())
        except (TypeError, ValueError, Blocked):
            return self._reject(peer, "submit", reference, "invalid_submission")
        keys = {(peer, kind, value) for kind, value in (
            ("request", r.request_id), ("correlation", r.correlation_id), ("idempotency", r.idempotency_key),
        )}
        with self.lock:
            existing = self.jobs.get(grant.job_id)
            if existing and existing.request == r:
                logging.getLogger(__name__).info("Factory replay peer=%r job=%s", peer, existing.job_id)
                return {**self._view(existing), "replayed": True}
            if existing or self.keys & keys or (self.root / grant.job_id).exists():
                return self._reject(peer, "submit", reference, "submission_conflict")
            job = JobRecord(r, grant.job_id, _now(), checked.decision_id)
            self.jobs[grant.job_id] = job
            self.keys.update(keys)
            return {**self._view(job), "replayed": False}

    def run_next(self):
        """Run one accepted job from the internal scheduler, with a fresh grant."""
        with self.lock:
            job = next((item for item in self.jobs.values() if item.state == "accepted"), None)
            if job is None:
                return
            job.state = "running"
        r = job.request
        state, reason = "blocked", "execution_not_authorized"
        report_digest = audit_digest = sim = None
        try:
            grant, _ = self._authorize(r, r.bemax_id, job.job_id, "start")
            if grant:
                factory = LocalFactory(None, RepairPolicy(0), provider=grant.provider, provider_id=grant.provider_id)
                root = factory.run(r.objective(), self.root, job_id=job.job_id,
                                   inspection=self.inspection, cached_archive=self.cached_archive)
                report = json.loads((root / "report.json").read_text())
                report_digest = digest(root / "report.json")
                audit_digest = report["audit_sha256"]
                state = ("completed" if report["gate_a"] else
                         "failed" if "failed" in report["states"].values() else "blocked")
                reason = None if state == "completed" else "local_pipeline_incomplete"
                simulation = None
                if state == "completed" and self.run_sim:
                    _, simulation = self._authorize(r, r.bemax_id, job.job_id, "simulate")
                    sim = {"result": SimResult.BLOCKED.value, "environment": "SIMULATED",
                           "reason": "simulation_not_authorized", "references": {}}
                if simulation:
                    # Reconcile Gate A against disk after authorization, before SIM ingestion.
                    self._evidence(replace(job, state=state, audit_sha256=audit_digest,
                                           report_sha256=report_digest), True)
                    sim.update(decision_id=simulation.decision_id,
                               evidence_reference=simulation.evidence_reference,
                               reason="simulation_evidence_unavailable")
                    try:
                        verdict, refs = self.run_sim(root, PROGRAMS[r.scaffold].archive)
                        if (verdict.environment == "SIMULATED" and isinstance(verdict.result, SimResult)
                                and (verdict.result is not SimResult.PASSED or
                                     (verdict.status == "published" and refs and check_package(root, refs)))):
                            sim.update(result=verdict.result.value, status=verdict.status,
                                       reason=verdict.reason, references=refs)
                    except Exception:
                        sim["reason"] = "simulation_unavailable"
        except Exception:
            state, reason = "failed", "execution_unavailable"
        with self.lock:
            job.state, job.reason, job.completed_at = state, reason, _now()
            job.report_sha256, job.audit_sha256, job.sim = report_digest, audit_digest, sim

    def read(self, peer: str, job_id: str, correlation_id: str, *, result=False):
        with self.lock:
            job = self.jobs.get(job_id)
            if (job is None or job.request.bemax_id != peer
                    or job.request.correlation_id != correlation_id):
                return self._reject(peer, "read", job_id, "job_unavailable")
            view = self._view(job)
        _, decision = self._authorize(job.request, peer, job_id, "result" if result else "status")
        if decision is None:
            return self._reject(peer, "read", job_id, "job_unavailable")
        view["read_decision_id"] = decision.decision_id
        if view["state"] in {"accepted", "running"} or job.audit_sha256 is None:
            return view
        try:
            return {**view, **self._evidence(job, result)}
        except (KeyError, OSError, TypeError, ValueError):
            return self._reject(peer, "read", job_id, "job_evidence_unavailable")

    def _evidence(self, job, result):
        root = self.root / job.job_id
        report_path, audit_path = root / "report.json", root / "audit.jsonl"
        report_bytes, audit_bytes = report_path.read_bytes(), audit_path.read_bytes()
        if (sha256(report_bytes).hexdigest() != job.report_sha256
                or sha256(audit_bytes).hexdigest() != job.audit_sha256):
            raise ValueError("evidence changed")
        report = json.loads(report_bytes)
        rows = [json.loads(line) for line in audit_bytes.splitlines()]
        if (report["job"] != job.job_id or report["audit_sha256"] != job.audit_sha256
                or any(row["job"] != job.job_id for row in rows) or report["gate_b"] is not False):
            raise ValueError("inconsistent runtime evidence")
        visible = {"states": report["states"], "audit": {"path": "audit.jsonl", "sha256": job.audit_sha256},
                   "report": {"path": "report.json", "sha256": job.report_sha256},
                   "stage_events": [{"type": row["event"], "action": row["action"]}
                                    for row in rows if row["event"] in {
                                        "task_passed", "task_failure", "dependency_block"}],
                   "authorization": [{"action": row["action"], "principal": row["principal"],
                                      "allowed": row["allowed"], "decision_id": row.get("decision_id"),
                                      "evidence_reference": row.get("evidence_reference")}
                                     for row in rows if row["event"] == "authorization"]}
        inspections = [row for row in rows if row["event"].startswith("icv_")]
        if result and inspections:
            visible["icv_events"] = inspections
        if not result or job.state != "completed":
            return visible

        r = job.request
        if reconcile(root) != "COMPLETE":
            raise ValueError("missing or inconsistent acceptance")
        manifest = root / "manifest.json"
        manifest_bytes = manifest.read_bytes()
        manifest_digest = sha256(manifest_bytes).hexdigest()
        data = json.loads(manifest_bytes)
        archive = PROGRAMS[r.scaffold].archive
        expected = {"job": job.job_id, "project": r.product_id, "version": r.product_version,
                    "scaffold": r.scaffold, "target": r.target}
        entries = data["sha256"]
        gates = [row for row in rows if row["event"] == "gate" and row["gate"] == "product_complete"]
        if (set(data) != {*expected, "sha256"} or any(data[k] != v for k, v in expected.items())
                or set(entries) != {archive, *DELIVERY_SUPPORT} or not check_package(root, entries)
                or report["gate_a"] is not True or len(gates) != 1 or gates[0]["approved"] is not True
                or gates[0]["manifest_sha256"] != manifest_digest or gates[0]["artifact_sha256"] != entries[archive]):
            raise ValueError("unverified delivery")
        sim = job.sim
        if sim and sim["references"] and not check_package(root, sim["references"]):
            raise ValueError("simulation evidence changed")
        return {**visible, "manifest": {"path": "manifest.json", "sha256": manifest_digest},
                "artifact": {"path": archive, "sha256": entries[archive]},
                "gate_a": {"result": "PASSED", "audit": visible["audit"]},
                "gate_b_sim": sim or {"result": "GATE_B_SIM_BLOCKED", "environment": "SIMULATED"}}
