"""Synthetic-only, read-only archive inspection. No Portal binding or registry."""

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from typing import Callable

from factory.intelligence.contracts import TaskAssignment
from factory.runtime.authorization import AuthorizationRequest, check_provider
from factory.runtime.portal_icv import PortalIcvAssignment

ACTION = "icv.inspect"
IDENTITY = "synthetic-icv-inspector"
ENVIRONMENT = "synthetic-local-stdio"


@dataclass(frozen=True)
class Lease:
    assignment: PortalIcvAssignment
    task: TaskAssignment
    environment: str
    identity_status: str
    assignment_status: str
    expires_at: datetime


@dataclass(frozen=True)
class Inspection:
    """Host-pinned expectations and independent lookup; never supplied by BEEMAX."""

    expected: PortalIcvAssignment
    resolve: Callable[[str, str], Lease | None]

    def verify(self, job, project, workspace, archive, tested_hash, provider, provider_id, record):
        scope = self.expected
        task = TaskAssignment(job, scope.step_id, "archive-inventory", ACTION)
        context = dict(assignment=asdict(scope), task=asdict(task), environment=ENVIRONMENT,
                       resource=str(workspace), synthetic=True)
        request = AuthorizationRequest(job, project, IDENTITY, IDENTITY, ACTION, str(workspace))

        def check(phase):
            lease = self.resolve(scope.icv_id, scope.assignment_id)
            if (type(lease) is not Lease or lease.assignment != scope or lease.task != task
                    or scope.project_id != project or scope.icv_id != IDENTITY
                    or scope.capability != task.capability or not scope.workflow_id
                    or not scope.assignment_id or not scope.step_id
                    or scope.provider != "synthetic" or scope.model != "inventory-v1"
                    or lease.identity_status != "active" or lease.assignment_status != "running"
                    or lease.environment != ENVIRONMENT or lease.expires_at.tzinfo is not timezone.utc
                    or datetime.now(timezone.utc) >= lease.expires_at):
                raise PermissionError("invalid assignment")
            decision = check_provider(provider, provider_id, request)
            record("icv_authorization", phase=phase, expires_at=lease.expires_at.isoformat(),
                   **asdict(decision), **context)
            if not decision.allowed or datetime.now(timezone.utc) >= lease.expires_at:
                raise PermissionError("inspection not authorized")
            return lease

        phase = "dispatch"
        try:
            with archive.open("rb") as stream:
                data = stream.read(1024 * 1024 + 1)
            if len(data) > 1024 * 1024 or sha256(data).hexdigest() != tested_hash:
                raise ValueError("unverified input")
            lease = check(phase)
            header = {"job": job, **asdict(scope)}
            record("icv_dispatch", **context)
            phase = "execute"
            result = _inspect(header.copy(), data)
            phase = "accept"
            if check(phase) != lease:
                raise PermissionError("assignment changed")
            if result != {**header, "sha256": tested_hash, "size": len(data)}:
                raise ValueError("invalid result")
            record("icv_result", result=result, lease_expiry=lease.expires_at.isoformat(), **context)
            return True
        except Exception as exc:
            record("icv_failure", phase=phase, error=type(exc).__name__, **context)
            return False


def _inspect(header, data):
    # Trusted fixed code only. No user commands, file paths or inherited environment.
    with TemporaryDirectory() as cwd:
        response = subprocess.run(
            [sys.executable, "-I", "-S", str(Path(__file__).with_name("synthetic_inspector.py").resolve())],
            cwd=cwd, env={}, input=json.dumps(header).encode() + b"\n" + data,
            timeout=2, check=True, capture_output=True,
        )
    return json.loads(response.stdout)
