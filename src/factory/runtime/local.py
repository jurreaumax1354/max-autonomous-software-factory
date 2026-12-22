"""Execute the built-in synthetic product without external connectors."""

import hashlib
from io import BytesIO
import json
import os
import re
import subprocess
import sys
from time import perf_counter_ns
from zipfile import ZIP_STORED, ZipFile, ZipInfo
from dataclasses import asdict, dataclass
from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
from typing import Callable
from uuid import uuid4
from datetime import datetime, timezone

from factory.core.models import JobId, Project
from factory.delivery.contracts import Gate
from factory.intelligence.contracts import TaskAssignment
from factory.pipelines.contracts import PipelinePlan, PipelineStage
from factory.quality.contracts import PermissionBoundary, RepairPolicy
from factory.runtime import acceptance
from factory.runtime.icv_inspection import Inspection, Lease
from factory.runtime.readiness import (
    SCAFFOLDS, component_inventory, readiness_evidence, select_scaffold, tier_inventory,
)
from factory.runtime.scaffolds import PROGRAMS
from factory.runtime.authorization import (
    AuthorizationProviderV1, AuthorizationRequest, check_provider,
)


@dataclass(frozen=True)
class Objective:
    project: Project
    scaffold: str = "unit-converter@1"
    target: str = "local-python"


DELIVERY_SUPPORT = ("source/__main__.py", "source/about.txt", "HANDOFF.txt")

# Accepted five-tier-production-001 fixture bytes, independent of cache contents.
FIXTURE_DIGESTS = {
    "queue-planner@1": "4a8bcec125eb8097f6de481bf35a39f4267444ab41e47e251a216099a67332d7",
    "progress-quest@1": "c7fbf9ea385a66648e914dfb7ca93f7d642964d76f66b90e7162f331311a5641",
    "scene-sim@1": "56dfda499692ab75e0378cfc9c7ee63fe110de54233a44fc7f74a11bc2b1a4cb",
    "session-sync@1": "e63e0425a3002990d1762687cfdf3586f039aefc916c0306ff7c3db0285e3977",
    "immersive-replay@1": "30f942b7552bea0f260e566c7f81ede093e80482123ce51ad428a9a8836b1fc8",
}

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
class Blocked(RuntimeError):
    """The requested capability or authorization is unavailable."""


class ProductDefect(RuntimeError):
    """The executable ran but failed its functional acceptance check."""


class AuthorizationLost(Blocked):
    """A previously authorized local workflow cannot complete a protected step."""


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_archive(source: Path, archive: Path) -> None:
    """Build a Python zip application without host timestamps or permissions."""
    with ZipFile(archive, "w") as package:
        for name in ("__main__.py", "about.txt"):
            entry = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3  # POSIX metadata, even on other hosts.
            entry.external_attr = 0o100644 << 16
            package.writestr(entry, (source / name).read_bytes(), compress_type=ZIP_STORED)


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
        if entry is None or objective.scaffold not in PROGRAMS:
            raise Blocked("no compatible registered executable scaffold")
        return PipelinePlan(entry.tier, tuple(PipelineStage(name, name) for name in TASKS))

    def run(
        self, objective: Objective, output_root: Path, *,
        cached_archive: bytes | None = None,
        faulty_fixture: bool = False, job_id: JobId | None = None, inspection: Inspection | None = None,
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
        authority = self.provider if self.provider is not None else self.authority
        fence = getattr(authority, "acceptance_fence", None)
        generation = getattr(fence, "generation", None)
        transaction = None
        inspection_result = None
        used_decisions = set()
        audit_head = hashlib.sha256()

        def record(event: str, **fields) -> None:
            nonlocal inspection_result
            if event == "icv_result":
                inspection_result = fields
            line = (json.dumps({"job": job, "event": event, **fields}, sort_keys=True) + "\n").encode()
            with evidence.open("ab") as stream:
                stream.write(line)
                audit_head.update(line)
                stream.flush()
                os.fsync(stream.fileno())

        def permit(action: str):
            expiry = None
            principal = PRINCIPALS.get(action)
            allowed = False
            fields = {"mode": "legacy_local"}
            if principal is not None and self.provider is not None:
                assert self.provider_id is not None
                request = AuthorizationRequest(
                    job, objective.project.id, principal, principal, action, resource,
                )
                # Keep the exact validated validity window without a second provider call.
                class Capture:
                    def decide(inner, query):
                        inner.response = self.provider.decide(query)
                        return inner.response

                capture = Capture()
                decision = check_provider(capture, self.provider_id, request)
                if decision.allowed:
                    expiry = capture.response.expires_at
                    if decision.decision_id in used_decisions:
                        raise AuthorizationLost("replayed decision")
                    used_decisions.add(decision.decision_id)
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
            return {**fields, "action": action, "principal": principal, "resource": resource}, expiry

        def command(args: list[str], *, cwd: Path, checked: bool = True) -> subprocess.CompletedProcess[str]:
            started = perf_counter_ns()
            result = subprocess.run(args, cwd=cwd, text=True, capture_output=True,
                                    timeout=15, env={"PATH": os.defpath, "GIT_CONFIG_NOSYSTEM": "1",
                                                     "GIT_CONFIG_GLOBAL": os.devnull})
            record("command", tool=Path(args[0]).name, code=result.returncode,
                   stdout=result.stdout, stderr=result.stderr,
                   elapsed_ns=perf_counter_ns() - started)
            if checked:
                result.check_returncode()
            return result

        source = workspace / "source"
        program = PROGRAMS.get(objective.scaffold)
        archive = workspace / program.archive if program else None
        delivery_files = (program.archive, *DELIVERY_SUPPORT) if program else ()

        def initialize() -> None:
            source.mkdir()
            command(["git", "init", "--quiet", "--template="], cwd=source)

        def write_source(defect: bool = False) -> None:
            assert program is not None
            payload = program.fault_source if defect else program.source
            if payload is None:
                raise Blocked("fault injection is unavailable for this scaffold")
            (source / "__main__.py").write_text(payload, encoding="utf-8")
            (source / "about.txt").write_text(program.asset, encoding="utf-8")

        def repair_source() -> None:
            nonlocal repair_count
            repair_count += 1
            record("repair_attempt", number=repair_count)
            write_source()

        def build() -> None:
            assert program is not None and archive is not None
            payload = (source / "__main__.py").read_text(encoding="utf-8")
            if payload not in (program.source, program.fault_source):
                raise Blocked("source does not match the trusted local scaffold")
            compile(payload, "__main__.py", "exec")
            if cached_archive is None or repair_count:
                build_archive(source, archive)
            else:
                # Cache hits still require build permission, exact source and fresh tests.
                if hashlib.sha256(cached_archive).hexdigest() != FIXTURE_DIGESTS.get(objective.scaffold):
                    raise Blocked("unknown fixture digest")

                with ZipFile(BytesIO(cached_archive)) as package:
                    if (package.namelist() != ["__main__.py", "about.txt"]
                            or any(package.read(name) != (source / name).read_bytes()
                                   for name in package.namelist())):
                        raise Blocked("cached archive does not match scaffold")
                archive.write_bytes(cached_archive)
                record("archive_reused", artifact_sha256=digest(archive))

        def test() -> None:
            nonlocal verified_archive
            assert program is not None and archive is not None
            before = digest(archive)
            # Stateful vectors share one disposable directory per attempt; they
            # never dirty source or accidentally inherit a previous attempt.
            with TemporaryDirectory(prefix="acceptance-", dir=workspace) as scratch:
                for case in program.cases:
                    result = command([sys.executable, "-I", str(archive), *case.args],
                                     cwd=Path(scratch), checked=False)
                    if result.returncode != case.status or result.stdout.strip() != case.stdout:
                        raise ProductDefect(f"unexpected product result for {case.args!r}")
            if digest(archive) != before:
                raise ProductDefect("archive changed during verification")
            verified_archive = before

        def inventory() -> None:
            record("dependencies", external_python_packages=[], runtime="Python 3.11+ and Git")

        def qualify() -> None:
            assert program is not None and archive is not None
            if verified_archive is None or digest(archive) != verified_archive:
                raise ProductDefect("archive differs from tested build")
            if ((source / "__main__.py").read_text(encoding="utf-8") != program.source
                    or (source / "about.txt").read_text(encoding="utf-8") != program.asset):
                raise ProductDefect("source differs from approved synthetic scaffold")
            if inspection is not None and not inspection.verify(
                    job, objective.project.id, workspace, archive, verified_archive,
                    self.provider, self.provider_id, record):
                raise Blocked("ICV inspection unavailable or unverified")
            record("qualification", scope="synthetic local Python CLI only",
                   artifact_sha256=verified_archive)

        def manifest_context() -> dict[str, str]:
            return {"job": job, "project": str(objective.project.id), "version": "1",
                    "scaffold": objective.scaffold, "target": objective.target}

        def package() -> None:
            nonlocal packaged_manifest, transaction
            assert program is not None
            example = " ".join(program.cases[0].args)
            (workspace / "HANDOFF.txt").write_text(
                f"Run: python3 {program.archive} {example}\n"
                "Source and original asset: source/\n"
                "Review manifest.json and audit.jsonl before reuse.\n"
                "Distribution: not evaluated externally; no deployment or publication.\n",
                encoding="utf-8")
            entries = {name: digest(workspace / name) for name in delivery_files}
            if entries[program.archive] != verified_archive or not check_package(workspace, entries):
                raise ProductDefect("package integrity check failed")
            payload = (json.dumps({**manifest_context(), "sha256": entries}, indent=2) + "\n").encode()
            result = {**manifest_context(), "product": str(objective.project.id),
                      "tier": objective.project.tier.value, "artifact": program.archive,
                      "artifact_sha256": verified_archive, "assignment": None,
                      "inspection": inspection_result}
            if inspection:
                if not inspection_result:
                    raise Blocked("missing inspection provenance")
                result["assignment"] = asdict(inspection.expected)

            def recheck():
                if digest(evidence) != audit_head.hexdigest():
                    raise Blocked("audit changed before acceptance")
                if getattr(authority, "acceptance_fence", None) is not fence:
                    raise Blocked("changed authorization source")
                if inspection:
                    scope = inspection.expected
                    lease = inspection.resolve(scope.icv_id, scope.assignment_id)
                    if (type(lease) is not Lease or lease.assignment != scope
                            or lease.identity_status != "active" or lease.assignment_status != "running"
                            or lease.environment != inspection_result["environment"]
                            or asdict(lease.task) != inspection_result["task"]
                            or lease.expires_at.isoformat() != inspection_result["lease_expiry"]
                            or datetime.now(timezone.utc) >= lease.expires_at):
                        raise Blocked("inactive or changed inspection assignment")

            def refresh():
                recheck()
                decision, expiry = permit("package")
                if hasattr(authority, "acceptance_scope"):
                    decision["bridge"] = authority.acceptance_scope(decision["decision_id"], result)
                return decision, expiry, recheck

            try:
                transaction = acceptance.accept(workspace, payload, result, fence, generation, refresh, record)
            except Exception as exc:
                record("acceptance_failure", recovery=acceptance.reconcile(workspace),
                       error=type(exc).__name__)
                raise Blocked("acceptance not finalized") from exc
            packaged_manifest = hashlib.sha256(payload).hexdigest()

        def complete() -> None:
            nonlocal gate_a
            assert program is not None
            payload = (workspace / "manifest.json").read_bytes()
            if hashlib.sha256(payload).hexdigest() != packaged_manifest:
                raise ProductDefect("Gate A manifest changed after packaging")
            document = json.loads(payload)
            context = manifest_context()
            if (not isinstance(document, dict) or set(document) != {*context, "sha256"}
                    or any(document[key] != value for key, value in context.items())):
                raise ProductDefect("Gate A manifest context mismatch")
            entries = document["sha256"]
            if (not isinstance(entries, dict) or set(entries) != set(delivery_files)
                    or entries.get(program.archive) != verified_archive
                    or not check_package(workspace, entries)):
                raise ProductDefect("Gate A manifest or artifact mismatch")
            if (digest(evidence) != audit_head.hexdigest()
                    or acceptance.reconcile(workspace) != "MANIFEST_COMMITTED"):
                raise ProductDefect("missing or inconsistent acceptance")
            record("gate", gate=Gate.PRODUCT_COMPLETE.value, approved=True, transaction=transaction,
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
            "components": component_inventory(),
            "qualification_evidence": readiness_evidence(
                objective.scaffold, states, audit_hash, gate_a=gate_a,
            ),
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
