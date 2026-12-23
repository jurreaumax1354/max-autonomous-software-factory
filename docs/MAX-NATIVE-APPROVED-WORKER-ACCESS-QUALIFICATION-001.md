<!-- coderabbit-ai-generated:v1 -->

# MAX-NATIVE-APPROVED-WORKER-ACCESS-QUALIFICATION-001

**Overall native-worker access: BLOCKED.** The inventory and owner requests are complete. No approved, callable Android or Apple worker was verified. No native job, registration, installation or authorization was attempted.

Parent 168eb66eaf85aa8002d7cbe79b4ca56d25d98926, shared branch TASK/MAX-NATIVE-APPROVED-WORKER-ACCESS-QUALIFICATION-001. WS12.json records the resulting revision. Four agents at peak: environments22 owned WS01/02/10; ci22 WS03; mii22 WS04/05/08; coordinator WS06/07/09/11/12, [archive reconciliation](../tools/native_access_review.py), [tests](../tests/test_native_access_review.py) and this report.

| Stream | Verdict | Finding |
|---|---|---|
| WS01 Android inventory | BLOCKED | Ubuntu has a CLI wrapper but no approved Java/Android compiler closure or remote assignment. |
| WS02 Apple inventory | BLOCKED | No Darwin/Xcode worker binding or approved endpoint. |
| WS03 CI inventory | BLOCKED | No Factory runner route in 48 commits. Portal 7205d487557dbe105c9640faceef37fdbd2e88aa has six workflow definitions with ten Ubuntu job selectors. No evidence they are available or approved for Factory. |
| WS04 MII | PARTIAL | Real scheduling and checkpoint logic, synthetic review only. |
| WS05 Governor | BLOCKED | No native provider binding, per-job decision, current lease, revocation feed or authoritative receipt. |
| WS06 Android specification | PASS | Separate Play and Direct requirements and binding hashes recorded; both execution gates blocked. |
| WS07 Apple specification | PASS | Device recipe and independent IPA boundary specified; execution blocked. |
| WS08 Identity and safety | PARTIAL | Local entry and cancellation checks; no remote worker identity or termination witness. |
| WS09 Custody | PARTIAL | Historical evidence replay verified. No native artifact or distributed acceptance. |
| WS10 Devices | BLOCKED | No approved ADB, physical device, simulator or lab route. |
| WS11 Handoffs | PASS | Requests prepared, not sent. No owner appointment inferred. |
| WS12 Integration | PASS | Reconciled pinned evidence without promoting any destination. |

## Access and owner action

Unavailable means missing here. Runner administration is inaccessible through the exposed approved interfaces; this does not establish provider denial or absence elsewhere. Portal CI is documented only. The observed local sandbox is not approved as a native worker. Stopped HTTP previews are not execution routes. No external provider or private credentials were queried. CI operators must identify an existing runner group and nonpublishing invocation route with current capacity, project allowlist, named owner, immutable image and evidence readback.

- **Android owner (WS06):** offline Linux, ≥1 GiB free, matched JDK 17, SDK 35 and Build Tools 35.0.0, AAPT2, D8 including its JAR. [Driver](../products/proof-world/mobile/android/build.py): Play uses proto resources, bundletool 1.18.2, validate and dump manifest. Direct independently builds binary resources, aligns via zipalign and verifies badging. Return inspection.json, independent hash and unsigned package. No Gradle requirement.
- **Apple owner (WS07):** approved macOS, stable Xcode ≥14 and independently verified build identifier, Swift ≥5.7, iPhoneOS SDK ≥16, SwiftUI, JavaScriptCore, CryptoKit, xcrun, lipo, vtool and codesign inspection. [Driver](../products/proof-world/mobile/ios/build.py): arm64 iPhoneOS 16 unsigned .app; return evidence.json plus independent inventory pin. IPA requires a separately approved signing and archive export path.
- **Lab owners (WS10):** approved development signing and test-only installation, device identifiers, test lease and diagnostics. Verify Play splits separately from Direct APK on API 24+ with compatible System WebView. Require a signed iOS device build or distinct simulator build; an unsigned device executable proves neither. Capture launch, input, movement, collision, guide, clock, save/relaunch, corrupted data recovery and diagnostics against the actual installed digest. Human testing is separate.
- **Joint owners (WS11):** submit nonsecret approval references through [owner intake](owner-evidence-intake-001.md). Empty-input assessment yielded six REQUEST_PREPARED entries and no verified approvals. This is a local inventory, not a provider lookup. Profile review lists 45 gaps including missing observation. The [connection review](operational-connection-readiness-001.md) uses isolated for emergency stop, distinct from mandatory process isolation.

## Governed sequence required before dispatch

1. Factory independently verifies Proof World 1.0.0 source, immutable plan, adapter bytes, recipe, destination and execution ID. The recipe binding digest covers the full branch, not a standalone recipe version.
2. Portal fbfe459d5741ca6438daa72f6dbee79652bea38f supplies MII graph and lifecycle ownership. The [adapter](../tools/mii_worker.mjs) only schedules artifact and qualification checks followed by reconciliation. There is **no supported native submission method**. The existing build scripts are local commands, not authenticated dispatch endpoints. The missing owner-approved connector must bind a unique invocation and task to a worker, assignment, actor, lease generation and scoped grant before entry. A checkpoint is never a grant.
3. [Governor](governor-factory-authorization-bridge-001.md) must verify readiness, manufacturing and execution authority, plus independent resource permission where applicable. Check identity, current scope, expiry and revocation immediately before execution and on result return. Enforce isolated read-only inputs, bounded private outputs, no credentials or egress, quotas, teardown and cancellation. Persist intent before signalling, reject stale results, require confirmed termination before acknowledgment and new authority for recovery.
4. Return attributable worker, toolchain, logs, inspection, artifact and qualification digests to [Factory custody](../tools/mobile_custody.py). Independently inspect package and identity. Require a single-use conditional commit ordered against withdrawal or an equivalent authenticated Governor receipt, then replay-safe readback. No worker may authorize acceptance or distribution. AUTH-4 remains separate.

## Reproduction

Python 3.14.4. From the repository root, use the original [preflight](MAX-MOBILE-NATIVE-BUILD-ENVIRONMENT-QUALIFICATION-001.md) archive at the path shown. No extraction, installation or remote calls required.

```sh
PYTHONPATH=src python3 -m tools.owner_attestations > /tmp/owner22.json
PYTHONPATH=src python3 -m tools.connection_readiness > /tmp/config22.json
NATIVE_PREFLIGHT_ARCHIVE="$WORKSPACE_ROOT/output/mobile-environment-qualification-001.zip" PYTHONPATH=src:tests python3 -m unittest -v test_native_access_review > /tmp/check22.log 2>&1
PYTHONPATH=src python3 -m tools.native_access_review "$WORKSPACE_ROOT/output/mobile-environment-qualification-001.zip" > /tmp/registry22.json
```

First two diagnostics exited 1 (expected missing evidence). Four new tests passed, zero failures/skips; registry generation exited 0. First verify the full predecessor ZIP and its 28 member hashes, then reconstruct the discovery projections before post-commit lineage was attached. The registry preserves Web and PWA, and marks all three native access routes BLOCKED. No build, package digest, runtime evidence or authenticated worker is inferred. Retained 20 environment and 54 worker tests, not rerun. No full Factory, Portal or browser suite. No new native build attempt.

Immutable profile: enabled false, environment nonproduction, max_spend_usd 0, external_distribution false. No provisioning, live grants, spending, signing, deployment, publication, push, merge, scheduling or release.
