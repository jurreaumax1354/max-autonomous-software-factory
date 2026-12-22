"""Execute the built-in synthetic product without external connectors."""

import hashlib
import json
import os
import re
import subprocess
import sys
import zipapp
from dataclasses import asdict, dataclass
from pathlib import Path
from shutil import which
from typing import Callable
from uuid import uuid4
from datetime import datetime, timezone

from factory.core.models import JobId, Project
from factory.delivery.contracts import Gate
from factory.intelligence.contracts import TaskAssignment
from factory.pipelines.contracts import PipelinePlan, PipelineStage
from factory.quality.contracts import PermissionBoundary, RepairPolicy
from factory.runtime.readiness import SCAFFOLDS, select_scaffold, tier_inventory
from factory.runtime.authorization import (
    AuthorizationProviderV1, AuthorizationRequest, check_provider,
)


@dataclass(frozen=True)
class Objective:
    project: Project
    scaffold: str = "unit-converter@1"
    target: str = "local-python"


DELIVERY_FILES = ("converter.pyz", "source/__main__.py", "source/about.txt", "HANDOFF.txt")

TASKS = {
    "initialize": (),
    "generate": ("initialize",),
    "build": ("generate",),
    "test": ("build",),
    "inventory": ("initialize",),
    "qualify": ("test", "inventory"),
    "package": ("qualify",),
    "complete": ("package",),
}
# These identities refer to trusted built-in handlers, not arbitrary plugins.
PRINCIPALS = {action: "local-icv:" + action for action in (*TASKS, "repair")}
GOOD_SOURCE = """import argparse

parser = argparse.ArgumentParser(description="Synthetic Celsius to Fahrenheit converter")
parser.add_argument("celsius", type=float)
args = parser.parse_args()
print(round(args.celsius * 9 / 5 + 32, 6))
"""


class Blocked(RuntimeError):
    """The requested capability or authorization is unavailable."""


class ProductDefect(RuntimeError):
    """The executable ran but failed its functional acceptance check."""


class AuthorizationLost(Blocked):
    """A previously authorized local workflow cannot complete a protected step."""


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_package(workspace: Path, entries: dict[str, str]) -> bool:
    # The manifest contains only flat files or contained source/evidence paths.
    root = workspace.resolve()
    for name, expected in entries.items():
        path = root / name
        if not path.resolve().is_relative_to(root) or not path.is_file() or digest(path) != expected:
            return False
    return bool(entries)


class LocalFactory:
    """Single process coordinator. No network or publication action is exposed."""

    def __init__(
        self, authority: PermissionBoundary | None, repair: RepairPolicy, *,
        provider: AuthorizationProviderV1 | None = None, provider_id: str | None = None,
    ):
        if (authority is None) == (provider is None) or (provider is None) != (provider_id is None):
            raise ValueError("configure exactly one permission path; provider requires an identity")
        if provider is not None and not provider_id:
            raise ValueError("provider identity is required")
        self.authority = authority
        self.provider = provider
        self.provider_id = provider_id
        self.repair = repair

    def plan(self, objective: Objective) -> PipelinePlan:
        entry = select_scaffold(objective.scaffold, objective.project.tier, objective.target)
        if entry is None:
            raise Blocked("no compatible registered executable scaffold")
        return PipelinePlan(entry.tier, tuple(PipelineStage(name, name) for name in TASKS))

    def run(
        self, objective: Objective, output_root: Path, *,
        faulty_fixture: bool = False, job_id: JobId | None = None,
    ) -> Path:
        """Execute the local graph; a provider run must name its preapproved job."""
        if self.provider is not None and job_id is None:
            raise ValueError("provider mode requires a preselected synthetic job ID")
        if job_id is not None and not re.fullmatch(r"synthetic-[0-9a-f]{32}", job_id):
            raise ValueError("invalid synthetic job ID")
        job = job_id or JobId("synthetic-" + uuid4().hex)
        workspace = output_root.resolve() / job
        workspace.mkdir(mode=0o700, parents=False)
        evidence = workspace / "audit.jsonl"
        states: dict[str, str] = {}
        repair_count = 0
        gate_a = False
        resource = str(workspace)
        verified_archive: str | None = None
        packaged_manifest: str | None = None
        job_blocker: str | None = None

        def record(event: str, **fields) -> None:
            with evidence.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"job": job, "event": event, **fields}, sort_keys=True) + "\n")
                stream.flush()
                os.fsync(stream.fileno())

        def permit(action: str) -> None:
            principal = PRINCIPALS.get(action)
            allowed = False
            fields = {"mode": "legacy_local"}
            if principal is not None and self.provider is not None:
                assert self.provider_id is not None
                request = AuthorizationRequest(
                    job, objective.project.id, principal, principal, action, resource,
                )
                decision = check_provider(self.provider, self.provider_id, request)
                allowed = decision.allowed
                fields = {
                    "mode": "provider_v1", "version": request.version,
                    "executor": request.executor, "project": request.project_id,
                    "reason": decision.reason, "provider_id": decision.provider_id,
                    "decision_id": decision.decision_id, "evidence_reference": decision.evidence_reference,
                }
            elif principal is not None and self.authority is not None:
                try:
                    allowed = self.authority.permits(principal, action, resource) is True
                except Exception as exc:
                    record("authority_unavailable", action=action, error=type(exc).__name__)
            record("authorization", action=action, principal=principal,
                   resource=resource, allowed=allowed, **fields)
            if not allowed:
                raise AuthorizationLost(action)

        def command(args: list[str], *, cwd: Path) -> subprocess.CompletedProcess[str]:
            result = subprocess.run(args, cwd=cwd, text=True, capture_output=True,
                                    timeout=15, env={"PATH": os.defpath, "GIT_CONFIG_NOSYSTEM": "1",
                                                     "GIT_CONFIG_GLOBAL": os.devnull})
            record("command", tool=Path(args[0]).name, code=result.returncode,
                   stdout=result.stdout, stderr=result.stderr)
            result.check_returncode()
            return result

        source = workspace / "source"
        archive = workspace / "converter.pyz"

        def initialize() -> None:
            source.mkdir()
            command(["git", "init", "--quiet", "--template="], cwd=source)

        def write_source(defect: bool = False) -> None:
            payload = GOOD_SOURCE.replace("+ 32", "+ 31") if defect else GOOD_SOURCE
            (source / "__main__.py").write_text(payload, encoding="utf-8")
            (source / "about.txt").write_text("Original synthetic converter asset\n", encoding="utf-8")

        def repair_source() -> None:
            nonlocal repair_count
            repair_count += 1
            record("repair_attempt", number=repair_count)
            write_source()

        def build() -> None:
            payload = (source / "__main__.py").read_text(encoding="utf-8")
            if payload not in (GOOD_SOURCE, GOOD_SOURCE.replace("+ 32", "+ 31")):
                raise Blocked("source does not match the trusted local scaffold")
            compile(payload, "__main__.py", "exec")
            zipapp.create_archive(source, archive, filter=lambda path: path.name in {"__main__.py", "about.txt"})

        def test() -> None:
            nonlocal verified_archive
            before = digest(archive)
            for input_, expected in [("0", "32.0"), ("100", "212.0"), ("-40", "-40.0")]:
                shell_result = command([sys.executable, "-I", str(archive), input_], cwd=workspace)
                if shell_result.stdout.strip() != expected:
                    raise ProductDefect(f"{input_} Celsius: expected {expected}")
            if digest(archive) != before:
                raise ProductDefect("archive changed during verification")
            verified_archive = before

        def inventory() -> None:
            record("dependencies", external_python_packages=[], runtime="Python 3.11+ and Git")

        def qualify() -> None:
            if verified_archive is None or digest(archive) != verified_archive:
                raise ProductDefect("archive differs from tested build")
            if (source / "__main__.py").read_text(encoding="utf-8") != GOOD_SOURCE:
                raise ProductDefect("source differs from approved synthetic scaffold")
            record("qualification", scope="synthetic local Python CLI only",
                   artifact_sha256=verified_archive)

        def manifest_context() -> dict[str, str]:
            return {"job": job, "project": str(objective.project.id), "version": "1",
                    "scaffold": objective.scaffold, "target": objective.target}

        def package() -> None:
            nonlocal packaged_manifest
            (workspace / "HANDOFF.txt").write_text(
                "Run: python3 converter.pyz 100\n"
                "Source and original asset: source/\n"
                "Review manifest.json and audit.jsonl before reuse.\n"
                "Distribution: not evaluated externally; no deployment or publication.\n",
                encoding="utf-8")
            entries = {name: digest(workspace / name) for name in DELIVERY_FILES}
            if entries["converter.pyz"] != verified_archive or not check_package(workspace, entries):
                raise ProductDefect("package integrity check failed")
            manifest = workspace / "manifest.json"
            manifest.write_text(json.dumps({**manifest_context(), "sha256": entries},
                                           indent=2) + "\n", encoding="utf-8")
            packaged_manifest = digest(manifest)

        def complete() -> None:
            nonlocal gate_a
            payload = (workspace / "manifest.json").read_bytes()
            if hashlib.sha256(payload).hexdigest() != packaged_manifest:
                raise ProductDefect("Gate A manifest changed after packaging")
            document = json.loads(payload)
            context = manifest_context()
            if (not isinstance(document, dict) or set(document) != {*context, "sha256"}
                    or any(document[key] != value for key, value in context.items())):
                raise ProductDefect("Gate A manifest context mismatch")
            entries = document["sha256"]
            if (not isinstance(entries, dict) or set(entries) != set(DELIVERY_FILES)
                    or entries.get("converter.pyz") != verified_archive
                    or not check_package(workspace, entries)):
                raise ProductDefect("Gate A manifest or artifact mismatch")
            record("gate", gate=Gate.PRODUCT_COMPLETE.value, approved=True,
                   scope="synthetic local Python CLI only", artifact_sha256=verified_archive,
                   manifest_sha256=packaged_manifest)
            gate_a = True

        handlers: dict[str, Callable[[], None]] = {
            "initialize": initialize, "generate": lambda: write_source(faulty_fixture),
            "build": build, "test": test, "inventory": inventory,
            "qualify": qualify, "package": package, "complete": complete,
        }

        def execute(name: str, handler: Callable[[], None]) -> None:
            permit(name)
            assignment = TaskAssignment(job, name, name, "Run trusted local handler")
            record("assignment", principal=PRINCIPALS[name], assignment=asdict(assignment))
            try:
                handler()
            except (OSError, ValueError, SyntaxError, subprocess.SubprocessError, ProductDefect, Blocked) as exc:
                record("task_failure", action=name, error=type(exc).__name__, reason=str(exc))
                raise
            record("task_passed", action=name)

        record("intake", project=str(objective.project.id), product=objective.project.product_name)
        record("classification", tier=objective.project.tier.value, target=objective.target)
        # A local git executable is a prerequisite, not evidence of operational AUTH-0.
        try:
            plan = self.plan(objective)
            record("plan", scaffold=objective.scaffold, stages=[s.name for s in plan.stages],
                   dependencies=TASKS)
            if which("git", path=os.defpath) is None:
                raise Blocked("local Git unavailable")
            component = SCAFFOLDS[objective.scaffold]
            record("readiness", scope="local runtime prerequisites only", git_available=True,
                   scaffold=objective.scaffold, version=component.version,
                   declared_maturity=component.maturity.value)
            for stage in plan.stages:
                name = stage.name
                if any(states.get(dep) != "passed" for dep in TASKS[name]):
                    states[name] = "blocked"
                    record("dependency_block", action=name)
                    continue
                try:
                    execute(name, handlers[name])
                except ProductDefect:
                    try:
                        while name == "test" and repair_count < self.repair.max_attempts:
                            execute("repair", repair_source)
                            try:
                                execute("build", build)
                            except Blocked:
                                states["build"] = "blocked"
                                raise
                            except (OSError, ValueError, SyntaxError, subprocess.SubprocessError):
                                states["build"] = "failed"
                                raise
                            try:
                                execute("test", test)
                            except ProductDefect:
                                continue
                            break
                        else:
                            states[name] = "failed"
                            continue
                    except Blocked:
                        states[name] = "blocked"
                        continue
                    except (OSError, ValueError, SyntaxError, subprocess.SubprocessError, ProductDefect):
                        states[name] = "failed"
                        continue
                except Blocked:
                    states[name] = "blocked"
                    continue
                except (OSError, ValueError, SyntaxError, subprocess.SubprocessError):
                    states[name] = "failed"
                    continue
                states[name] = "passed"
        except Blocked as exc:
            job_blocker = str(exc)
            record("job_blocked", reason=job_blocker)
        if not gate_a:
            record("gate", gate=Gate.PRODUCT_COMPLETE.value, approved=False,
                   reason="local product completion not established",
                   completion_stage=states.get("complete", "not_run"))
        record("gate", gate=Gate.DISTRIBUTION_COMPLETE.value, approved=False,
               reason="no destination response or external distribution authorization")
        audit_hash = digest(evidence)
        (workspace / "implementation-control.json").write_text(json.dumps({
            "job": job,
            "observed_at": datetime.now(timezone.utc).isoformat(),
            "scope": "local job evidence; no maturity promotion or operational readiness",
            "requested_scaffold": objective.scaffold,
            "catalog_by_tier": tier_inventory(),
            "dependencies": TASKS,
            "stage_outcomes": states,
            "job_blocker": job_blocker,
            "blocked_or_failed_stages": [name for name, outcome in states.items() if outcome != "passed"],
            "audit_reference": {"path": "audit.jsonl", "sha256": audit_hash},
            "replacement_policy": "explicit compatible version only; no automatic retry with another scaffold",
        }, indent=2) + "\n", encoding="utf-8")
        (workspace / "report.json").write_text(json.dumps({
            "job": job, "scaffold": objective.scaffold, "tier": objective.project.tier.value,
            "states": states, "repairs": repair_count, "gate_a": gate_a,
            "gate_b": False, "local_delivery_ready": gate_a,
            "operational_authorization_verified": False,
            "audit_sha256": audit_hash,
        }, indent=2) + "\n", encoding="utf-8")
        return workspace
