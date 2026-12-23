<!-- coderabbit-ai-generated:v1 -->

# MAX-FACTORY-PARALLEL-ACCELERATION-001

**PARTIAL · local integration and qualification review only.** Baseline 971cc8152d3d07d742d8c3f0d9a7d8a4ce20a28e; task/max-factory-parallel-acceleration-001. The post-commit integrated-regression-results.json records the resulting revision and file hashes. The [readiness work](MAX-FACTORY-INTEGRATION-READINESS-001.md) was carried forward without a separate implementation commit.

## Coordination and results

Peak four concurrent agents (one coordinator, three additional workers), 16 workstreams. First independent batch: history, browser environment and runtime, native adapters, SIM and MII. Second batch: delegated baseline inventory, rights/Governor and BRIDGE, concurrent with the coordinator's evidence projections and tests. Dependencies below specify final joins; independent discovery did not wait. The coordinator owned both reports, [readback](../tools/integration_readiness.py), [scope tests](../tests/test_integration_readiness.py), [MII probe](../tests/mii_checkpoint_probe.mjs) and merged evidence. sim17 owned the [SIM probe](../tests/sim_package_probe.mjs). Each agent owned the matching JSON files in factory-parallel-execution-plan.json. No concurrent repository file edits by different owners.

| ID | Stream | Verdict | Finding | Required owner | Inputs |
|---|---|---|---|---|---|
| 1 | Architecture | PASS | 44 baseline commits and U01–U07 traced. | Factory | Independent |
| 2 | Manufacturing core | PASS | Reusable U06 scope and receipt readback, with first-party adapters. | Factory | 1 |
| 3 | Web/PWA preservation | PASS | Two PWA transactions and one parent Web transaction; pinned bytes unchanged. | Factory | 2 |
| 4 | Installed PWA | BLOCKED | No approved registered installation and launcher route. | Chromium environment owner | Independent |
| 5 | Android AAB | BLOCKED | Missing first-party Android project and approved SDK/bundletool worker. | Android export and Play owners | Independent |
| 6 | Direct APK | BLOCKED | Missing first-party Android project, approved build, alignment and device path. | Android direct owner | Independent |
| 7 | Apple iOS | BLOCKED | Missing first-party iOS exporter and approved stable Xcode worker. | Apple export and macOS owners | Independent |
| 8 | MAX-BRIDGE | PARTIAL | Local candidate binding verified. No authenticated transport or receipt. | MAX-BRIDGE | 2, 3 |
| 9 | MAX-SIM | PARTIAL | Both real packages rejected; compatible simulation profile requires approval. | MAX-SIM | Independent |
| 10 | MII | PARTIAL | Real read-only graph and local SQLite recovery tested. No production leases or durable cancellation. | MII and Factory | Independent |
| 11 | Governor | PARTIAL | Historical acceptance bound to local scope; remote conditional commit absent. | Governor and custody | 2 |
| 12 | Rights | PARTIAL | Five evidence groups defined. Title, operations and destination rights unverified. | MAX rights reviewer | Independent |
| 13 | Qualification automation | PASS | Independent branch evidence comparison and quarantine verified locally. | Factory QA | 2, 3 |
| 14 | Evidence custody | PARTIAL | Local journal survives reopen; distributed reconstruction not proven. | Custody and MII | 3, 10 |
| 15 | MAX PLAY | PARTIAL | Tab evidence retained; installed, human and MAX PLAY execution unverified. | MAX PLAY and human QA | Independent |
| 16 | Integrated regression | PASS | 37 affected tests passed; no rebuild, browser changes or dispatch. | Factory coordinator | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 |

## Reconciliation and implementation

U01 intake → U02 discovery → U03 Web/PWA or U04 Android or U05 Apple → U06 evidence → U07 export reconciliation. Native fixture recipes are not Proof World exporters. U07 fixture-only validation remains unchanged. The PWA is a separate first-party derivative of one Web acceptance; its execution ID must never be applied to the parent Web branch.

The read-only tool starts with the trusted Web pin and two independently retained PWA index pins. After the original reconcilers run, it matches the U06 record to the receipt, decision, transaction, historical expiry, source, intake, production plan, execution plan, adapter and recipe, artifact, audit and manifest. A mismatched derivative checkpoint quarantines that branch. A missing parent package also invalidates dependent evidence. A corrupt shared index or missing root of trust stops review. A review result is not dispatchable. Use only protected local custody trees and independently held checkpoints; co-located data and hashes alone do not establish trust.

Reuse [U06 checks](../src/factory/quality/universal.py) and [provenance comparison](../src/factory/quality/provenance.py) for new adapters. The review entry point currently understands the two accepted Proof World layouts. It returns SAME_ATTEMPT for the repeated Web receipt and OBSERVED_EQUAL for the two PWA transactions. The latter have distinct audit, browser and transaction evidence. Generic observations without a matching field stay unverified. No new build was run.

| Target | Current boundary |
|---|---|
| Web | max-native-esmodule-web/v1; accepted ZIP a0202f1b8eeb194b7a2b92c7f8f66af44f7bbcd0a4c1c5259f2fb3f953cc2100 |
| web+pwa | max-native-esmodule-pwa/v1; ZIP d91f4c4333c5f8e5b729656101e707dc2c8cfec33c70c5f3087969f2d3a16385. Offline tab evidence only. |
| Google Play | Compatible first-party Android source → JDK 17, SDK 35, build tools 35.0.0, AAPT2 and D8 → module → bundletool → product.aab. Verify bundle identity and generated device APKs independently. |
| Direct Android | Separate Android target → resource and DEX packaging → zipalign → product.apk. Validate alignment, identity and signing under separate authority. AAB evidence cannot qualify APK. |
| Apple | First-party iOS source → approved stable macOS/Xcode and iPhoneOS SDK, Swift or Clang and actool → inspect unsigned archive, privacy and entitlements. Separate signing, export, simulator and device gates. |

The detailed native assessments specify actual U04/U05 paths, missing tools, approval and signing limits. None provides a native receipt. For installed PWA, the available Preview services were stopped, with no new authorized launcher route. Preserve the [installed-session protocol](MAX-NATIVE-FIRST-PARTY-INSTALLED-PWA-QUALIFICATION-001.md). Request an authorized persistent profile already containing the exact registered app, controlled launcher, profile alias, offline cold starts, restart and update traces. MAX PLAY owns player access and witnessed runtime observations; a human evaluator must separately record playability.

## Integration boundaries

- MII at Portal fbfe459d5741ca6438daa72f6dbee79652bea38f: icvs/mii-execution.ts ran a 14-node dependency graph checking two indexes, ten evidence files and two digest joins. Four concurrent slots; thrown failures stop new scheduling but drain active callbacks. No durable cancellation. apps/worker/src/mii-lifecycle.ts ran its checkpoint SQL against a disposable local SQLite adapter with synthetic tasks. Actor/run isolation, restart, partial retry and terminal success preservation passed. The test loads the original hash function without staff JWT dependencies. No live identity or remote database was exercised.
- A failed adapter may return a failed result rather than throwing. Dependents must inspect prerequisite states. Session withdrawal prevented journal writes but did not prevent callback entry. Require authenticated worker assignment, pre-action and pre-commit checks, lease generation, durable cancellation acknowledgment, scope-verified checkpoints and restart checks. Never convert a graph result to permission.
- MAX-BRIDGE: factory-bridge-review/v1 binds each local candidate. Require independent account, environment, channel, approved policy, expiring grant, idempotency key, challenge and verified history via [destination verification](../src/factory/runtime/destination_verification.py). Unknown writes require readback before retry. Rejections require a new reviewed attempt. No connector or transfer.
- MAX-SIM Portal 7205d487557dbe105c9640faceef37fdbd2e88aa rejects web+pwa scope, deployment manifest shape and non-Python inventory. A separately approved simulation profile must bind the original bytes and map scope explicitly; do not alias or inject dummy Python files.
- Governor: require a conditional authoritative write or equivalent authenticated receipt over the binding digest, actor, assignment, grant generation, result, current policy and revocation state. Persist unique consumption and replay-safe readback. The local fence cannot order remote withdrawal.
- Rights evidence review is a proposal. Require identity, component provenance, independently verified ownership or license scope, operational permissions and separate account/channel/territory-specific distribution authority. No legal clearance or live authorization inferred.

## Reproduction

Python 3.14.4 and Node 24.21.0. Restore the original pwa15-3 and pwa15-4 trees under /tmp from the verified [PWA package evidence](MAX-NATIVE-FIRST-PARTY-PWA-MANUFACTURING-001.md), archive SHA-256 7743c0e3e11d1b9b299cfd787c672ab9ff5b885545d0ff2e7ae95229c1b08129. Use already available local Portal Git objects. No fetch, installation or browser action required.

```sh
PYTHONPATH=src python3 -m tools.integration_readiness --run /tmp/pwa15-3 e103d6adca6e22737538c28697253c4525c429eb5fa024778744e14d5de20c16 --run /tmp/pwa15-4 a081282aeb4480e0df76a662a98d42c6b0928a72c3fdde34acfcdab8d819425b >/tmp/assessment18.json
PYTHONPATH=src:tests python3 -m unittest -v test_connection_readiness test_distribution_evidence >/tmp/readiness17.log 2>&1
PWA_CUSTODY_A=/tmp/pwa15-3 PWA_CUSTODY_B=/tmp/pwa15-4 PYTHONPATH=src:tests python3 -m unittest -v test_integration_readiness test_destination_verification >/tmp/reg18.log 2>&1
node tests/mii_checkpoint_probe.mjs "$WORKSPACE_ROOT/repos/portal-recovery-001.git" /tmp/pwa15-3
node tests/sim_package_probe.mjs ../max-portal /tmp/pwa15-3 > /tmp/sim17.log 2>&1
```

37 distinct tests passed: 14 connection/distribution, 12 custody and receipt, 4 MII, 7 SIM. The MII log is split into the first three and the subsequent graph test. Initial probe harness failures (extensionless TS import, TS transformation and Node test-runner argument parsing) were corrected. No remaining failures or skips in selected checks. Retained prior 67 tests including 10 U07, 9 atomic and 7 Governor tests; no duplicate counting. The original fixture index and archive pins are in evidence-custody-readiness.json. No full Factory or Portal suite, browser rerun, signed simulation, native build, installed or human trial. Profile unchanged: enabled false, environment nonproduction, max_spend_usd 0, external_distribution false. No activation, provisioning, signing, grants, external dispatch, scheduling, push, merge or release.