<!-- coderabbit-ai-generated:v1 -->

# MAX-FACTORY-FULL-CHAIN-QUALIFICATION-001

**PASS — complete local synthetic end-to-end qualification.** Operational manufacturing, external distribution and live receipt trust remain blocked. The scope is the five accepted Python CLI fixtures, one archive inspection capability and one simulated distribution profile.

## Compatibility and execution trace

Factory HEAD 0695c5f69fdd3de328cbbf410e50e7e10e55a547 contained ada12f6 (BEEMAX), 33d27f7 (SIM) and 1d17624 (five products). Portal c92bd4e33bb9bdc0423660a2ed5c3e90d6ee3624 contained fb7f92d (SIM). Both started clean. Portal fixture revision 7205d487557dbe105c9640faceef37fdbd2e88aa. Request v1, local-manufacture-v1, product version 1, local-python, manifest and signed SIM v1 agree. The earlier hosts were fixed to Queue Planner, with different request correlation and job IDs. No wire schema or protected binding change was required.

1. [Driver](../tools/full_chain.py) starts Portal scripts/beemax-python-factory-fixture.mjs for each product. Real ToolExecutor and ApprovalService use synthetic approvals and stdio, not deployed services. BEEMAX submits submit-{job}, correlation={job}, idempotency once-{job}. The [host](../tools/bemax_factory_fixture.py) derives an independent expected request from a host-selected catalog entry and job. No caller-supplied assignment. [Inbox](../src/factory/runtime/bemax_interop.py) checks the fingerprint and reauthorizes submit, start, status, simulate and result. Replays cannot schedule another run.
2. [LocalFactory](../src/factory/runtime/local.py) checks each stage. Under build permission, reuse only digest-pinned accepted archives with the exact generated source and asset. Retest bytes and create a fresh job-bound manifest. [Inspection](../src/factory/runtime/icv_inspection.py) uses synthetic-icv-inspector, assignment-{job}, workflow-{job}, synthetic-local-stdio and icv.inspect across tiers. Only input bytes change. Dispatch and acceptance require matching active lease and fresh synthetic provider decisions. No Portal ICV role was assigned this capability.
3. Factory verifies the ICV digest, delivery contents and manifest at Gate A. It reconciles those digests again after permission for simulation. The [SIM adapter](../tools/sim_distribution_exercise.py) submits exact bytes and a new challenge. Portal scripts/max-sim-distribution-fixture.mjs checks synthetic local scope; apps/worker/src/max-sim-distribution.ts replays the event history and returns a simulated observation signed by the fixture process.
4. [GateBSimVerifier](../src/factory/runtime/sim_distribution.py) uses a separately pinned ephemeral Ed25519 public key, issuer sim-fixture-worker, destination max-sim:local-distribution, policy local-synthetic-policy@1 and a one-minute freshness bound. Each job uses a different temporary keypair. The private key is discarded. Archived public keys allow offline integrity checks, not operational authentication or fresh replay. The challenge remains independent of job correlation; signed scope.job_id carries the correlation.
5. BEEMAX reads completed execution, Gate A PASSED, validated → submitted → accepted → published (SIMULATED), GATE_B_SIM_PASSED and Gate B-EXT BLOCKED. The driver reconciles the readback with disk including hashes, audit attribution and detached signature. The manufacturing report's gate_b=false is retained; simulated evidence is separate.

## Qualification matrix

All five checks in each group are local. Hashes are SHA-256 prefixes. The complete record is full-chain-001/results.json; look up each job directory for trace.json, audit.jsonl, implementation-control.json, report.json, manifest.json, executable, sim-receipt.json, sim-receipt.sig and sim-fixture-public-key.pem.

| Product | Job = correlation | Artifact / manifest | BEEMAX submit / AUTH / ICV assignment / execution / artifact | A / ingestion / signed SIM publication / B-SIM / readback |
| --- | --- | --- | --- | --- |
| Queue Planner | synthetic-debc7228659f432f922eb390863414d7 | 4a8bcec125eb / dbcd9a133baa | PASS ×5 | PASS ×5 |
| Progress Quest | synthetic-71d0a4c3b3ec42229718c86bd2953b58 | c7fbf9ea385a / 51ce7fc69a6c | PASS ×5 | PASS ×5 |
| Orbital Survey | synthetic-a10b768816504fbead6594a1a73c7db2 | 56dfda499692 / 94344ab8b631 | PASS ×5 | PASS ×5 |
| Session Sync | synthetic-be20a60a618c4912b27900013712fce3 | e63e0425a300 / 33edfc99dd5f | PASS ×5 | PASS ×5 |
| Immersive Replay | synthetic-317c960166b34d63bf108e6a5da4ea0b | 30f942b7552b / 457f8a1d59a7 | PASS ×5 | PASS ×5 |

## Verification and recovery

119 tests passed, zero skips (tests.txt). The seven previous skips required both a compiled model and runner paths. The existing fixture generates keys locally. The full chain performed five additional cross-process executions.

- [Inbox](../tests/test_bemax_interop.py) and [ICV](../tests/test_icv_inspection.py): unauthorized submit/read, duplicate request, wrong identity/assignment, revocation before or during work, timeout, partial failure, provenance and tampering. Portal runner also checks correlation mismatch, transport timeout and retrieval failure.
- [Containment](../tests/test_full_chain.py): malformed cache or denied ICV blocks completion; artifact or manifest substitution during simulation authorization prevents ingestion. Denied simulation preserves Gate A only. Signed rejection, publication failure and rollback surface as failed SIM gates on readback, without duplicate dispatch.
- [SIM](../tests/test_sim_distribution.py): invalid signature, foreign key/issuer/destination, stale or replayed evidence, changed manifest, wrong product/version/target, submission timeout, acceptance alone, rollback and fresh retry. Negative cases are isolated jobs or component-level fixture attempts, not events from the successful canonical job.
- Strict checks passed for the BEEMAX adapter and SIM model. Portal npm test --offline exited 127: Vitest unavailable, no installed dependencies or cached Vitest. Portal Vitest (including Worker, Pages and route tests) and max-core Vitest did not run. No D1 migrations, full workspace build/typecheck or Playwright runs. The exercised boundary is the compiled Portal tools and local simulator.

## Reproduction

From Factory, sibling max-portal, Bash, Python 3.14.4, Node 24.21.0, OpenSSL 3.5.5 and cached TypeScript 5.9.3. Use fresh output paths. Omit --qualification to build from the catalog if accepted files are unavailable.

~~~bash
npm exec --offline --package typescript@5.9.3 -- tsc --strict --target es2022 --module nodenext --noEmit ../max-portal/apps/worker/src/bemax/tools/python-factory.ts
npm exec --offline --package typescript@5.9.3 -- tsc --strict --target es2022 --module nodenext --outDir /tmp/max-sim-build ../max-portal/apps/worker/src/max-sim-distribution.ts
npm exec --offline --package typescript@5.9.3 -- tsc --noCheck --target es2022 --module nodenext --outDir /tmp/max-bemax-build ../max-portal/apps/worker/src/bemax/tools/{python-factory,registry,executor,approval-service}.ts
export MAX_SIM_TEST_MODEL=/tmp/max-sim-build/apps/worker/src/max-sim-distribution.js MAX_SIM_TEST_RUNNER="$PWD/../max-portal/scripts/max-sim-distribution-fixture.mjs" PYTHONPATH=src
python3 -W default -m unittest discover -s tests -v
python3 -m tools.full_chain ../max-portal /tmp/max-bemax-build /tmp/fresh-chain --qualification "$WORKSPACE_ROOT/output/five-tier-production-001/qualification.json"
~~~

## Remaining authority

Founder track approval stands. [BEEMAX and Portal owners](beemax-factory-interoperability-001.md) must approve private transport, caller authentication and evidence custody. [ICVS operator and environment owner](icv-factory-operational-integration-001.md) must confirm an active identity, permitted task, assignment resolution and isolated execution interface. Governor and manufacturing authority must bind a scoped, revocable job decision with expiry, zero-spend limits and attributable audit. [MAX-SIM and Portal owners](max-sim-factory-distribution-001-execution-report.md) must establish nonproduction receipt trust and transport. Gate B-EXT separately requires a selected destination, approved eligibility and evidence, and AUTH-4. None was activated.
