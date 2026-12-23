<!-- coderabbit-ai-generated:v1 -->

# U05 · Synthetic Apple archive operator guide

The [planner](../src/factory/runtime/execution_plan.py) accepts one ios-app-store target via --ios. Use an offline, disposable worker with a private writable jobs directory, no keychain identities, no developer account and egress disabled by its owner. The local runner limits its child environment and arguments; it does not supply OS sandboxing. Never use production input. Plan and permission remain separate.

## Engine and dependency matrix

| Input | Recognition and closure | Action |
|---|---|---|
| Swift | U02 ios + Fixture.swift; exact [project and source](../src/factory/runtime/ios_project.py) | Select unsigned Release recipe; require swiftc |
| Objective-C | U02 ios + main.m under identical project restrictions | Same recipe with clang |
| Flutter | U02 pubspec and Dart entry | Block: SDK, CocoaPods and plugin closure unverified |
| React Native | Manifest dependency and U01 lock | Block: JS bundle, native modules and SDK closure unverified |
| Unity | Editor version and C# source | Block: editor and iOS export unverified |
| Other, mixed, workspace, extra phases or targets | Unsupported by v1 | Reject; never evaluate imported workspaces, dependencies or build scripts |

The [reviewed profile](../src/factory/runtime/ios_profile.py) pins template digests, policy and family mapping. A declaration cannot override detection. Dependency verification means exact source-only template closure, not Apple SDK availability. Register additional templates through code review, version and pin changes, failure tests and host-specific qualification.

## Reproduce

From the Factory root with Python 3.11+ and an empty private directory in U05_ROOT, use the source input and request.json from the evidence bundle, without its old records, or generate them as follows:

```bash
export PYTHONPATH=src:tests
python3 - <<'PY'
import json, os
from pathlib import Path
from test_ios_production import native, write_source, REQUEST
root = Path(os.environ["U05_ROOT"])
(root/"jobs").mkdir(mode=0o700)
write_source(root/"input", native())
(root/"request.json").write_text(json.dumps(REQUEST))
PY
python3 -m factory.runtime.product_intake "$U05_ROOT/records" --source "$U05_ROOT/input" --request "$U05_ROOT/request.json" > "$U05_ROOT/intake.json"
```

Retain audit_sha256 from intake.json independently as U05_CHECKPOINT. Inspect and independently retain the plan digest before dispatch; recompute on the intended host. Use main.m instead of the default Swift source by calling native("main.m") in a fresh root.

```bash
python3 -m factory.runtime.execution_plan "$U05_ROOT/records" ios-demo "$U05_CHECKPOINT" "$U05_ROOT/input" --ios > "$U05_ROOT/plan.json"
python3 -m tools.ios_production "$U05_ROOT/records" ios-demo "$U05_CHECKPOINT" "$U05_ROOT/input" "$U05_ROOT/plan.json" "$U05_ROOT/jobs" --synthetic
```

A blocked run exits nonzero. Keep the private job directory and audit.jsonl; read [reconcile](../src/factory/runtime/acceptance.py) with the job path. Never infer acceptance from the archive. Quarantine interrupted output and preserve the checkpoint. Do not reuse or delete a prior job directory to force replay. Require investigation and fresh permission for a new isolated attempt.

## Validation and signing boundary

The four files are the project, exact source, icon.png and ios.json (see [fixture](../tests/test_ios_production.py)). V1 accepts only a 1024-square RGB PNG with one IDAT, iPhone family, 16.0 deployment target, generated UILaunchScreen, synthetic org.example identifier, matching three-part version and positive build number. Entitlements and capabilities must be empty. Privacy is explicitly pending owner review. No privacy manifest, screenshots, legal clearance, entitlement approval or store listing is inferred.

Only unsigned local archive export is permitted. Simulator/debug, test-signed, development-signed and distribution-signed configurations are separately represented and refused. No signer selection, provisioning update, account, certificate, profile or key input is supported. The [adapter](../src/factory/runtime/ios_archive.py) disables signing and requires an explicit unsigned diagnostic plus archive inspection. Missing proof blocks acceptance.

Require an approved Mac with Xcode at /Applications/Xcode.app, iPhoneOS SDK, actool, codesign and compiler. Xcode must already be prepared. Verify scheme availability and tool versions on that worker. The archive command has a 300-second timeout. Fixture.xcarchive.zip preserves file modes and normalizes container timestamps; Xcode byte reproducibility remains unverified. This review ZIP is **not** an IPA. Signed export and validation require a separately reviewed path, owner-controlled signing scope, independent device checks and fresh authorization. No submission is included.
