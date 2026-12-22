<!-- coderabbit-ai-generated:v1 -->

# MAX-ICV-FACTORY-OPERATIONAL-INTEGRATION-001

**PASS — local synthetic ICV integration qualified for archive inspection only. Operational: BLOCKED.**
Factory baseline ada12f68806905f03d3280639fd2ec170658f78c. Portal evidence below is source inspection at c92bd4e33bb9bdc0423660a2ed5c3e90d6ee3624, except for the locally executed BEEMAX tools. No additional authoritative ICVS repository was established in the workspace.

## Identity, assignment and authority trace

Paths relative to jurreaumax1354/max-portal:

| Boundary | Source and observed behavior |
| --- | --- |
| Administration | `apps/worker/src/routes/icv-registry.ts` icvRegistryApi requires Governor; records role, supervisor, domain, permissions, memory scopes and tools. Metadata cannot authorize execution. `services/icv-registry/transitions.ts` icvTransitions: inactive → active (supervisor required), active → suspended or archived, suspended → active or archived; archived terminal. `apps/worker/d1/runtime-icv-seed.sql` analysis-icv, writer-icv and review-icv are inactive seeds. No live resolution. `icvs/index.ts` ICVSBridge.forgeFrame handles cognitive frames, not registry access. |
| Assignment | `apps/worker/src/routes/projects.ts` projectsApi creates workflow and assignment identifiers per step; requesting Governor starts, with a live session in production. `apps/worker/d1/migrations/0034_project_orchestration.sql` orchestration_step_claimed records project actor, workflow and ICV, moving assigned → accepted → running and emitting step_started. assignmentTransitions allows completed or failed and failed → assigned. Separate `apps/worker/src/routes/research-runtime.ts` researchRuntimeApi checks Governor and assignment request replay; no general delegation to Python. |
| Transport | `apps/worker/src/types.ts` Env.PROJECT_ICV_EXECUTOR is an optional Fetcher. `apps/worker/src/index.ts` wraps the environment via `apps/worker/src/embedded-project-icv.ts` withEmbeddedProjectICV. Explicit binding wins; otherwise both flags in `wrangler.toml` and configured provider, model and budget checks are required for an embedded fetcher. `wrangler.project-icv.toml` declares portal-project-icv-executor with production configuration and public previews disabled. Neither configuration establishes deployment or permission. |
| Dispatch | `apps/worker/src/project-orchestration.ts` processProject checks active capability and leases; non-research steps use private fetch to https://project-icv.internal/execute. `apps/worker/src/project-icv-gateway.ts` handleProjectICV validates gatewayTargets (analysis, writing, review), projectId, stepId, workflowId, assignmentId, icvId, capability, task and reviewedInputs against running records, lease and Governor session. Claim and result fences check continuing eligibility. project_icv_operations tracks request hashes. Results require review. `apps/worker/test/gateway.test.ts` lines 276–334 exercise a fixture inference path (inspected only). |
| Product authority | `apps/worker/src/factory-authority.ts` factoryGrant records a Governor product marker in security_audit; factoryAuthorized and factoryFence consult staff_sessions including revoked_at and expires_at. This is Portal product scope, not the Factory job grant. No approved translation to Python AuthorizationProviderV1 or independent operational assignment expiry record was verified. |

## Factory path and readiness

Reuse [PortalIcvAssignment](../src/factory/runtime/portal_icv.py) for identity and step correlation, not correlate_project_icv_draft as manufacturing proof. Portal's actual gateway has no archive-inventory target. [Inspection.verify](../src/factory/runtime/icv_inspection.py) is synthetic-only. The [fixture](../tools/bemax_factory_fixture.py) supplies one host-pinned assignment and a five-minute lease lookup, never registry writes. BEEMAX cannot supply an assignment. The existing [v1 inbox](../src/factory/runtime/bemax_interop.py) pins the request fingerprint and job to the resolved grant, prevents duplicate dispatch and checks each read. Rejections log peer and reference; these local process logs are not durable custody.

[LocalFactory.run](../src/factory/runtime/local.py) retains readiness and all normal permissions. Inside qualify, after tests and source verification, the host matches TaskAssignment, project, step, workflow, active identity, running lease and environment. [check_provider](../src/factory/runtime/authorization.py) independently checks the synthetic inspector as principal and executor, action icv.inspect, exact job/project/workspace, validity, revocation, local-only and zero spend. A fixed [child process](../src/factory/runtime/synthetic_inspector.py) receives metadata and ≤1 MiB tested bytes on stdin, with empty environment, temporary cwd and two-second deadline. This trusted program is not a sandbox for arbitrary plugins. No continuous cancellation claim: re-resolution and fresh authorization fence acceptance; withdrawal discards output. Factory verifies every echoed identity, byte count and SHA-256. Any failure blocks qualification and packaging. No ICV dispatch on unconfigured ordinary jobs.

Existing audit digest binds icv_authorization → icv_dispatch → icv_authorization → icv_result or icv_failure. Optional result-only icv_events carries that evidence through [BEEMAX v1](beemax-factory-interoperability-001.md); status conveys stage progress. Attribution relies on trusted local code and pinned job state, not independent identity attestation.

## Execution and evidence

Python 3.14.4 / Node 24.21.0. Run from Factory with a fresh empty jobs directory and the sibling Portal checkout:

~~~sh
npm exec --yes --package typescript@5.9.3 -- tsc --noCheck --target es2022 --module nodenext --outDir /tmp/max-bemax-build ../max-portal/apps/worker/src/bemax/tools/{python-factory,registry,executor,approval-service}.ts
MAX_ICV_FIXTURE=1 node ../max-portal/scripts/beemax-python-factory-fixture.mjs /tmp/max-bemax-build "$PWD" "$(mktemp -d)"
PYTHONPATH=src python3 -m unittest discover -s tests -v
~~~

Portal ToolExecutor → FactoryInbox → Queue Planner job synthetic-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa → synthetic-icv-inspector → authorized result fixture-correlation-v1. Gate A local pass. SIM and EXT blocked; distribution requires separate AUTH-4. Output icv-001/trace.json reconciled to job/audit.jsonl, report.json, manifest.json and queue-planner.pyz (SHA-256 4a8bcec125eb8097f6de481bf35a39f4267444ab41e47e251a216099a67332d7). tests.txt: 106 passed, seven optional SIM tests skipped without model and signing runner. inspection-tests.txt: nine [inspection tests](../tests/test_icv_inspection.py) passed including two added afterward (108 distinct passes). Covered identity substitution, suspension, expiry, scope, missing grant, revoked authority/assignment, timeout, partial failure, provenance, tampering, replay and unauthorized reads. Portal fixture JS emitted without type checking; full Portal suite not run.

## Operational dependencies

Founder track authorization MAX-FACTORY-OPERATIONAL-INTEGRATION-APPROVAL-001 stands. No named appointment, private binding access, live identity or grant verified. [Owner packet](operational-integration-001-icv.md) remains pending:

1. ICVS/kernel operator: return appointment, active identity/capability and permitted task mapping, assignment resolution and result evidence contract. Select a supported task or approve an extension explicitly; do not map the synthetic inspector onto a draft role.
2. Portal environment owner: approve isolated nonproduction transport, caller/audience, permitted environment, binding mode, resource ceiling, access window and audit custody. No production configuration reuse.
3. Governor and manufacturing authority: jointly bind the exact step/assignment to one Factory job, principal, executor, action and workspace via an approved provider connector. Supply validity, revocation control and auditable deny/revoke tests. Verify correlated decisions and reviewed output before promotion. No request sent, private binding invoked or operational grant issued.
