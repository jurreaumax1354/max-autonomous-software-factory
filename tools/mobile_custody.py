"""Local source reservations and unsigned inspection readback. No transfer or grants."""

import re

from factory.runtime.acceptance import _hash
from factory.runtime.android_package import inspect_archive
from factory.runtime.android_profile import JAVA, OUTPUTS, PLAY
from factory.runtime.product_intake import _digest
from tools.proof_world_mobile import IOS, ROOT, TARGETS
from tools.integration_readiness import pinned


def branch(prepared, source_pin, target):
    """The coordinator supplies its independently retained source.json digest."""
    plan = pinned(prepared / "source.json", source_pin)
    if (plan["contract"] != "proof-world-mobile-source/v1" or plan["targets"] != TARGETS
            or plan["distribution"] is not False or target not in TARGETS):
        raise ValueError("unapproved mobile plan")
    engine = prepared / "engine.js"
    if engine.is_symlink() or _hash(engine.read_bytes()) != plan["engine_sha256"]:
        raise ValueError("engine substitution")
    apple = target == IOS
    folder = ROOT / ("ios" if apple else "android")
    inputs = [folder / "build.py", folder / ("ProofWorld.swift" if apple else "MainActivity.java")]
    if not apple:
        inputs.extend(ROOT.parents[2] / "src/factory/runtime" / name
                      for name in ("android_package.py", "android_profile.py"))
        inputs.append(ROOT.parents[2] / "tools/native_workers.py")
    binding = dict(source_plan=source_pin, source=plan["source"], product=plan["product"],
                   version=plan["version"], application_id=plan["application_id"], target=target,
                   recipe="proof-world-ios-unsigned/v1" if apple else f"proof-world-{target}/v1",
                   adapter={p.name: _hash(p.read_bytes()) for p in inputs},
                   engine_sha256=plan["engine_sha256"],
                   expected="ProofWorld.app" if apple else OUTPUTS[target])
    return dict(binding=binding, branch_id=_digest(binding))


def _toolchain(binding, receipt):
    """Validate tool identity from the independently pinned unsigned inspection."""
    apple = binding["target"] == IOS
    if apple:
        versions = receipt["toolchain"]
        hashes = versions["tool_sha256"]
        required = {"swiftc", "lipo", "vtool"}
        fields = {"xcode", "compiler", "sdk", "sdk_path"}
    else:
        versions = receipt["versions"]
        hashes = receipt["tools"]
        required = {"java", "javac", "android.jar", "aapt2", "d8", "d8.jar"}
        fields = {"jdk", "platform", "build_tools", "aapt2", "d8"}
        if binding["target"] == PLAY:
            required.add("bundletool.jar")
            if versions.get("bundletool") != "1.18.2":
                raise ValueError("wrong bundletool version")
        else:
            required.add("zipalign")
        if (receipt["adapter_sha256"] != binding["adapter"]["build.py"]
                or not re.fullmatch(r"17(?:\.\d+){0,3}", versions["jdk"])
                or versions["platform"] != "35" or versions["build_tools"] != "35.0.0"):
            raise ValueError("wrong Android adapter or toolchain")
    if (set(hashes) != required or any(not re.fullmatch("[a-f0-9]{64}", v) for v in hashes.values())
            or any(not isinstance(versions.get(k), str) or not versions[k].strip() for k in fields)):
        raise ValueError("incomplete toolchain evidence")
    return _digest({"versions": versions, "tools": hashes})


def inspect(branch_record, job, inspection_pin):
    """Reconcile a trusted worker's inspection; unsigned intermediates remain blocked."""
    b = branch_record["binding"]
    target = b["target"]
    apple = target == IOS
    if target not in TARGETS or b["expected"] != ("ProofWorld.app" if apple else OUTPUTS[target]):
        raise ValueError("unrecognized destination or artifact")
    receipt = pinned(job / ("evidence.json" if apple else "inspection.json"), inspection_pin)
    if (_digest(b) != branch_record["branch_id"] or receipt["recipe"] != b["recipe"]
            or receipt["signing"] != "unsigned"):
        raise ValueError("wrong inspection scope")
    _toolchain(b, receipt)
    package = job / b["expected"]
    if package.is_symlink():
        raise ValueError("unsafe package")
    if apple:
        identity = receipt["identity"]
        if (identity["CFBundleIdentifier"] != b["application_id"]
                or identity["CFBundleShortVersionString"] != b["version"]
                or identity["CFBundleVersion"] != "1" or receipt["inputs"]["ProofWorld.swift"]
                != b["adapter"]["ProofWorld.swift"] or receipt["inputs"]["build.py"] != b["adapter"]["build.py"]
                or receipt["inputs"]["engine.js"] != b["engine_sha256"]):
            raise ValueError("Apple inputs changed")
        paths = list(package.iterdir())
        if any(p.is_symlink() or not p.is_file() for p in paths):
            raise ValueError("unexpected app member")
        members = {p.name: _hash(p.read_bytes()) for p in paths}
        if (set(members) != {"Info.plist", "ProofWorld", "engine.js"}
                or members != receipt["files"] or members["engine.js"] != b["engine_sha256"]):
            raise ValueError("changed app inventory")
        return _digest(members)
    if (receipt["target"] != target or receipt["artifact"] != OUTPUTS[target]
            or receipt["identity"] != dict(application_id=b["application_id"], version_name=b["version"],
                                           version_code=1)
            or receipt["inputs"]["assets/engine.js"] != b["engine_sha256"]
            or receipt["inputs"][JAVA] != b["adapter"]["MainActivity.java"]
            or receipt["members"].get(("base/" if target == PLAY else "") + "assets/engine.js") != b["engine_sha256"]
            or inspect_archive(package, target) != receipt["members"]
            or _hash(package.read_bytes()) != receipt["sha256"]):
        raise ValueError("changed Android package")
    return receipt["sha256"]


def records(scope, execution, log, reason, *, job=None, inspection_pin=None):
    if not execution or not reason or not log or (job is None) != (inspection_pin is None):
        raise ValueError("incomplete execution record")
    artifact = None if job is None else inspect(scope, job, inspection_pin)
    if _digest(scope["binding"]) != scope["branch_id"]:
        raise ValueError("changed branch")
    qualification = dict(contract="mobile-local-qualification/v1", **scope, execution=execution,
                         log_sha256=_hash(log), reason=reason, inspection_sha256=inspection_pin,
                         artifact_sha256=artifact, status="BLOCKED", authorization=None,
                         installed=False, runtime_verified=False, gate_a=False)
    handoff = dict(contract="mobile-bridge-reservation/v1", **scope, execution=execution,
                   qualification_sha256=_digest(qualification), artifact_sha256=artifact,
                   authorized=False, transferred=False, accepted=False, status="BLOCKED")
    return qualification, handoff

def worker_result(scope, execution, worker, environment, job, exit_code, log, inspection_pin=None):
    """Coordinator readback only. A local worker label is not an authenticated grant."""
    if not worker or not environment or not isinstance(exit_code, int):
        raise ValueError("missing worker observation")
    target = scope["binding"]["target"]
    if exit_code == 0:
        if not inspection_pin:
            raise ValueError("missing worker inspection")
        state = "UNSIGNED_INSPECTED"
        reason = "unsigned intermediate; signing and runtime qualification outstanding"
    else:
        if inspection_pin:
            raise ValueError("failed execution cannot provide an artifact")
        preflight = log.startswith(b"BLOCKED:") and not job.exists() and not job.is_symlink()
        state = "BLOCKED" if preflight else "FAILED"
        reason = log.decode().strip() if preflight else "worker failure; quarantine job"
    qualification, reservation = records(scope, execution, log, reason,
                                        job=job if not exit_code else None, inspection_pin=inspection_pin)
    toolchain = None
    if not exit_code:
        path = job / ("evidence.json" if target == IOS else "inspection.json")
        toolchain = _toolchain(scope["binding"], pinned(path, inspection_pin))
    observation = dict(contract="mobile-worker-observation/v1", worker=worker,
                       worker_authenticated=False, environment_sha256=_digest(environment),
                       toolchain_sha256=toolchain, exit_code=exit_code, build=state,
                       package="INSPECTED_UNSIGNED" if not exit_code else "NOT_VERIFIED",
                       qualification=qualification, reservation=reservation,
                       installation="BLOCKED", runtime="NOT_TESTED", distribution=False)
    return {"observation": observation, "sha256": _digest(observation)}


def destination_registry(previous, results):
    """Create a derivative report, preserving the original Web and PWA entries."""
    targets = dict(previous["targets"])
    if (set(results) != set(TARGETS) or previous["product"] != "proof-world"
            or set(targets) != set(TARGETS) | {"web", "web+pwa"}):
        raise ValueError("incomplete destination set")
    executions = set()
    for target, result in results.items():
        row = result["observation"]
        q = row["qualification"]
        binding = q["binding"]
        if (_digest(row) != result["sha256"] or _digest(q) != row["reservation"]["qualification_sha256"]
                or _digest(binding) != q["branch_id"] or binding["target"] != target
                or binding["product"] != previous["product"] or q["execution"] in executions
                or any(binding[k] != targets["web"]["identity"][k] for k in ("source", "version"))):
            raise ValueError("inconsistent worker observation")
        executions.add(q["execution"])
        targets[target] = dict(first_party_recipe=binding["recipe"], implementation="IMPLEMENTED_UNQUALIFIED",
                               build=row["build"], package=row["package"], artifact_sha256=q["artifact_sha256"],
                               installation=row["installation"], runtime=row["runtime"],
                               observation_sha256=result["sha256"], destination_qualified=False,
                               authorization="NONE", distribution="BLOCKED")
    return dict(contract="mobile-destination-review/v1", previous_sha256=_digest(previous),
                product=previous["product"], targets=targets, operational=False, distribution_authorized=False)
