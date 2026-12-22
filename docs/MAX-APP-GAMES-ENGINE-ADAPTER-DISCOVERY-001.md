<!-- coderabbit-ai-generated:v1 -->

# MAX AUTONOMOUS APP & GAMES FACTORY — U02

## Plan from a checkpoint

Start with [U01](MAX-APP-GAMES-INTAKE-PLAN-001.md) and its independently retained audit digest. From a trusted Factory checkout with a trusted Python installation, use disjoint read-only source, private record store and operator output paths:

```sh
PYTHONPATH=src python3 -m factory.runtime.execution_plan /trusted/plans sample-game \
  "$RETAINED_AUDIT_SHA256" /approved/export
PYTHONPATH=src python3 -m factory.runtime.execution_plan /trusted/plans sample-game \
  "$RETAINED_AUDIT_SHA256" /approved/export --expect "$EXECUTION_PLAN_SHA256"
```

Retain the first JSON response outside the source, and independently checkpoint its sha256. Exit zero means discovery completed; inspect each branch's blockers. Invalid history, changed source, catalog pin failure or stale --expect fails the command. No scheduling API. Re-run before any subsequent authorized handoff; changes require review and a new checkpoint.

[execution-plan/v1](../src/factory/runtime/execution_plan.py) reconciles the U01 head, then compares the full inventory from one bounded pass. It reads only those same bytes for classification. The digest covers the parent plan and checkpoint, request, source hash, job, detected evidence, catalog pin, normalized probe state, requirements, limits and task graph. Use U01's canonical JSON convention. The ExecutionRecord links both digests. The host inventory is an input; changes invalidate the plan. No current time, free-byte noise or machine-specific source root enters the digest.

## Evidence and compatibility

[engine-detection/v1](../src/factory/runtime/engines.py) separates operator declarations, detection paths, inferred hints and verified status. Version claims are manifest evidence only. The [scanner](../src/factory/runtime/source_snapshot.py) adds inert native source/config text to U01, retaining size, path and executable restrictions. Existing U01 exports are not rewritten. Supply source-only roots without binaries, generated trees, executable wrappers or installed dependencies. Full product workspaces can exceed this profile.

| Evidence | Local planning rule |
|---|---|
| Static index.html | Infer static-web only without conflicting project markers or nonlocal direct references. Static inventory recipe requires supported Python. Dynamic imports and closure still need independent validation. |
| package.json plus packages lock | React 19 and Vite 8 candidate; require Node 24, npm 11 and Vite 8 under this planning policy. Marketplace reference: max-portal apps/marketplace/package.json. No dependency downloads. |
| lib/main.dart and narrow Flutter pubspec syntax | Recognize exact environment pin if supplied. Dart SDK constraints and declared dependencies are hints. The 3.50.2 recipe comes from max-portal scripts/validate-selene.sh, not a version inferred from product version. Flutter wrapper folders are platform evidence. |
| Android root app manifest, Gradle and Kotlin/Java; Xcode project native target and Swift/Objective-C | Detect native families, record native files. No standalone native recipe qualified. |
| Unity ProjectVersion, Unreal EngineAssociation, Godot application section | Marker only; no editor or recipe assumed. Unknown or competing engines block automatic selection. |

Declarations must agree with the family or build-system label. Recognition is intentionally conservative: no full YAML, Gradle or Xcode evaluator, dynamic plugin discovery, transitive lock verification or SDK attestation. npm and pub candidates remain unresolved pending independent offline dependency proof. Source scripts are never executed.

## Registry and readiness

[production-catalog/v1](../src/factory/runtime/production_catalog.py) extends local planning without changing the ten executable Python scaffold entries. All three recipe and five package-adapter/v1 descriptor versions are 1.0.0. Review changes in trusted source, increment affected versions, independently recalculate and review the catalog SHA-256 pin, then rerun the [tests](../tests/test_engine_discovery.py). The pin covers all descriptor fields and is checked before resolution. It protects against drift, not replacement of trusted Factory code. No input-supplied commands, paths, pins or plugins.

ADAPTER_NOT_FOUND, ADAPTER_DISCOVERED and ADAPTER_INCOMPATIBLE describe local discovery. The adapter field is the descriptor; state is the branch verdict. Candidate is diagnostic only; recipe is null on failed resolution. ADAPTER_AVAILABLE, ADAPTER_READY_FOR_BUILD, ADAPTER_BUILD_QUALIFIED, ADAPTER_EXPORT_QUALIFIED and ADAPTER_DISTRIBUTION_AUTHORIZED are reserved for separately evidenced decisions, never emitted by this planner. No MAX-wide registry designation or live MAX-BRIDGE connection.

[Probes](../src/factory/runtime/toolchains.py) trust host-managed /usr/local/bin and /usr/bin, never a project PATH. Only Node and GCC run fixed version queries at / with an empty environment except locale and a two-second timeout. Python uses its runtime version; npm uses local metadata. Other tools are presence-only. Record configuration presence, not values. Disk threshold applies to /, not a reserved quota. READY is version evidence, PARTIAL is incomplete, MISSING is absent from configured locations, INCOMPATIBLE is a host or version mismatch, NOT_PROBED includes failures/timeouts, NOT_APPLICABLE means no required tool. No installs, build or signing.

Linux x86_64 baseline: Python 3.14.4, Node 24.21.0, npm 11.19.0, GCC 15.2.0; root free space at least 1 GiB. No configured SDK variables detected.

| Target | Readiness limit |
|---|---|
| ios-app-store | Linux incompatible; Xcode and codesign missing. |
| google-play | Android SDK under /opt/android-sdk, Gradle, javac and adb missing; AAB only. |
| android-direct | Same host gaps, separate APK, installer and upgrade checks. |
| web | Static planning possible. Vite, tsc, Flutter and Dart missing from probe roots. No build adapter implemented. |
| web+pwa | Separate Web-dependent branch, Lighthouse missing. No install/offline qualification. |

## Isolation and next boundary

One shared immutable inventory precedes per-target prepare, build, candidate package, validation, acceptance and manifest tasks. Inputs are the pinned plan and outputs of depends_on. PWA also consumes the exact Web candidate. Workspaces are relative digest/target names under a future trusted private attempt root. Never share writable trees. Fail and isolate dependent branches, preserve diagnostics, reconcile before retry and allocate a fresh authorized attempt. No inherited secrets, network or spending. Require approved CPU, memory and timeout ceilings before dispatch.

All tasks are non-dispatchable. U03 must use [existing authorization](../src/factory/runtime/authorization.py) and [atomic acceptance](atomic-authorization-acceptance-001.md), with fresh job, identity, lease, environment and revocation checks. Local transactional acceptance PASS; distributed freshness PARTIAL pending Governor/custody conditional commit or authoritative receipt. Keep AUTH-3, AUTH-4, Gate A, Gate B-SIM and Gate B-EXT independent.

Run `PYTHONPATH=src python3 -m unittest discover -s tests -p test_engine_discovery.py -v` and repeat with test_product_intake.py. These exercise synthetic trees and local probes only.
