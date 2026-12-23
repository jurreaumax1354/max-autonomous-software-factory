<!-- coderabbit-ai-generated:v1 -->

# U03 coordination boundary

**MII integration NOT VERIFIED.** The [enterprise request](/code/tasks/7e6ca3ca-0cb6-4758-ba47-12f1904af578) identifies MAX INSTANTANEOUS INSTANTIATION as execution doctrine. Factory 2a6b81d and max-portal 7205d487557dbe105c9640faceef37fdbd2e88aa provided no identifiable MII worker binding or approved endpoint. No standalone MII checkout was visible. Portal max-core/runtime/index.ts Scheduler.schedule/advance and max-core/test/core.test.ts show in-memory coordination. max-core/docs/RuntimeSlice.md explicitly excludes scheduler jobs and persistence from snapshot recovery. Do not treat that API as an MII implementation.

## Concrete local seam

[run and branch](../tools/web_production.py) consume the verified [U02 task graph](../src/factory/runtime/execution_plan.py). The optional coordinator argument is a trusted Factory-side adapter factory taking max_workers=2, returning a context manager with submit(callable, *args) and future.result(). The local implementation uses ThreadPoolExecutor only for independent source hashing and safe markup preparation inside the authorized build. Exceptions stop the branch. Neither function is an imported script. The host creates exclusive mode-0700 per-job directories. Browser access is serial. This is not a new scheduler or a claim about MII's wire format.

## Future owner handoff

MII owns instantiation, coordination and worker teardown. Before replacing the local pool, obtain its actual approved interface and bind the following requirements:

| Factory input | Required MII result and verification |
|---|---|
| Pinned plan and source SHA-256, target, task ID, attempt and dependency IDs | Persistent correlation with unique workspace lease; no mutable source sharing or duplicate completion |
| Approved action, executor, ceiling, environment and authorization reference | Isolated nonproduction host, no inherited credentials or external egress, bounded deadline, revocation and emergency cancellation evidence |
| Immutable task inputs and expected outputs | Attributed output hashes, start/end, status, stdout/stderr, usage and checkpoints, or specific failure |
| Interrupted task and last independently retained audit digest | Reconcile without side-effect replay; isolate dependents and require fresh permission for a new attempt |

Factory owns task eligibility, manufacturing state, independent validation and [acceptance](atomic-authorization-acceptance-001.md). MAX-BRIDGE owns destination integration. Governor retains authorization. MII completion cannot issue an acceptance or manifest. Operational use requires the actual MII owner, environment, transport, persistence and cancellation tests plus independent custody and a Governor conditional commit or authoritative receipt. No approval inferred.