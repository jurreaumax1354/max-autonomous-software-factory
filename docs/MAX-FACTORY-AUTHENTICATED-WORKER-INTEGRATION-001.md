<!-- coderabbit-ai-generated:v1 -->

# MAX-FACTORY-AUTHENTICATED-WORKER-INTEGRATION-001

**PARTIAL.** Local review only. Parent 873e78ed1a1756696ab4902c2dcfaece7cf5e11e, branch task/max-factory-authenticated-worker-integration-001. The post-commit integrated-execution-security-regression.json records the resulting commit and file hashes.

Peak four agents for twelve streams. Coordinator: WS01–06 and WS12, [adapter](../tools/mii_worker.mjs), [tests](../tests/test_mii_worker.mjs), [loader](../tests/pinned_mii.mjs), [baseline probe](../tests/mii_checkpoint_probe.mjs) and this report. sim17: WS07–08 [handoff](../tools/bridge_handoff.py) and [tests](../tests/test_bridge_handoff.py); runtime17: WS09 [readback](../tools/integration_readiness.py) and [tests](../tests/test_integration_readiness.py); native17: WS10–11 evidence only. The common input is a trusted, pinned Factory custody comparison. No worker chooses its own scope.

| WS | Boundary | Local verdict | Evidence and limitations |
|---|---|---|---|
| 1 | MII adapter | PASS | Pinned MII schedules two independent byte checks then a join; the Factory validates both parent proofs. |
| 2 | Pre-entry | PASS | Under the SQLite writer lock recheck session, grant, task, execution, actor, assignment, worker capability, generation and time immediately before entry. Check again on return. |
| 3 | Cancellation | PARTIAL | Intent and session revocation survive restart. Abort signal and guard fence active work; CANCEL_PENDING becomes CANCELLED only after all RUNNING rows settle. No process termination or orphan clearance. |
| 4 | Worker leases | PASS | Synthetic capability per assignment, distinct invocation and grant per destination; READY renewal invalidates prior generation. Revocation is run-wide. Wrong capability or late results fail. |
| 5 | Checkpoint custody | PARTIAL | Actor and invocation scoped MII journal; verify exactly one successful proof per task against assignment and scope. Restart can recover accepted history by receipt hash, never permission. Local SQLite only. |
| 6 | Governor | PARTIAL | Conditional local review transaction verifies both artifact and qualification bytes, prior acceptance, eligibility, product, source, intake, plans, recipe, adapter, destination, execution, leases and grant. Remote authority absent. |
| 7 | BRIDGE | PARTIAL | Local issuer journal verifies destination, manifest, package and single-use receipt. Retry once only after proven non-delivery. No remote transfer or authenticated destination provider. |
| 8 | SIM | PARTIAL | Retain rejection of deployment manifests, non-Python inventory and unsupported PWA scope. Separate simulation input profile needs SIM owner approval and executable validation. |
| 9 | Lineage | PARTIAL | Bind acceptance decision to exact task, reject reused decision IDs and inconsistent timelines, quarantine invalid parents. Historical receipts do not establish current authority. |
| 10 | Exporters | BLOCKED | No recovered Proof World native project exporter. Play AAB needs bundle generation and inspection; direct APK requires separate alignment and device checks; iOS needs an Apple project and approved stable macOS/Xcode archive worker. |
| 11 | Installed PWA | BLOCKED | No approved persistent profile, registration and OS launcher route. Environment owner must supply all three and enable standalone cold-start, offline, update and restoration evidence. |
| 12 | Regression | PASS | 54 current tests passed, no failures or skips; retained controls checked separately. |

## Control and recovery

Portal fbfe459d5741ca6438daa72f6dbee79652bea38f supplies icvs/mii-execution.ts and apps/worker/src/mii-lifecycle.ts. The loader extracts only sha256 from access.ts; no staff authentication is exercised. Raw MII still permits callback entry after withdrawal while refusing checkpoint writes. Route protected reviews exclusively through SyntheticMiiWorker.execute. This adapter covers read-only review callbacks, not arbitrary production workers. The coordinator, local clock, callbacks and database are trusted. MII owns scheduling and checkpoint SQL.

A grant permits only this graph. READY → RUNNING is committed before entry, then authority is checked again without an asynchronous gap. Long-running callbacks must consult guard before continuing. Synchronous work cannot be preempted. Stop order is the local writer transaction order. Deny new work and discard late results; a crash between result and journal writes requires reconciliation, never implicit replay. Do not clear stranded assignments on timeout. Keep the final receipt hash independently: recover verifies the actor and original proofs without resuming work. A local synthetic worker review does not replace Gate A, confer rights or permit delivery.

For production, MII and custody owners must authenticate workers, fence stale generations and confirm termination. Governor must serialize revocation against single-use acceptance at the same authority or return a verifiable receipt binding all review inputs, decision generation, policy and commit order. Reconcile unknown commits before retry. BRIDGE needs independent destination authorization, authenticated transport and receipt readback. See [prior boundaries](MAX-FACTORY-PARALLEL-ACCELERATION-001.md).

## Verification

Node 24.21 and Python 3.14.4. Use already staged local Portal objects and both original PWA custody trees as described in the predecessor. Commands from repository root:

```sh
PYTHONPATH=src python3 -m tools.integration_readiness --run /tmp/pwa15-3 e103d6adca6e22737538c28697253c4525c429eb5fa024778744e14d5de20c16 --run /tmp/pwa15-4 a081282aeb4480e0df76a662a98d42c6b0928a72c3fdde34acfcdab8d819425b >/tmp/assessment19.json
node tests/mii_checkpoint_probe.mjs "$WORKSPACE_ROOT/repos/portal-recovery-001.git" /tmp/pwa15-3 >/tmp/mii19.log 2>&1
node tests/test_mii_worker.mjs "$WORKSPACE_ROOT/repos/portal-recovery-001.git" /tmp/pwa15-3 /tmp/assessment19.json > /tmp/workers19.log 2>&1
PWA_CUSTODY_A=/tmp/pwa15-3 PWA_CUSTODY_B=/tmp/pwa15-4 PYTHONPATH=src:tests python3 -m unittest -v test_integration_readiness
PYTHONPATH=src:tests python3 -m unittest -v test_bridge_handoff > /tmp/bridge19.log 2>&1
```

31 worker, 4 MII, 12 lineage and 7 handoff checks. The interrupted acceptance test aborts a SQLite statement; the orphan test seeds a stranded assignment. Neither proves host crash durability. Retained seven SIM checks and prior 67 manufacturing/control checks including 10 U07 and nine atomic tests, excluded from current counts. No full Factory or Portal rerun, browser change, native compilation or artifact rebuild.

- Web SHA-256: a0202f1b8eeb194b7a2b92c7f8f66af44f7bbcd0a4c1c5259f2fb3f953cc2100
- PWA SHA-256: d91f4c4333c5f8e5b729656101e707dc2c8cfec33c70c5f3087969f2d3a16385

Profile preserved: enabled false, environment nonproduction, max_spend_usd 0, external_distribution false. No live grants, provisioning, signing, spending, publication, scheduling or external actions.
