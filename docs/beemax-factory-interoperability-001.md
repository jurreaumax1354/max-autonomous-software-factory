<!-- coderabbit-ai-generated:v1 -->

# MAX-BEEMAX-FACTORY-INTEROPERABILITY-001

**PASS — local synthetic interoperability qualified.** The Portal BEEMAX
tool executor used a local transport to submit a job to the Python Factory,
observe its status, and read back its exact delivery and simulated distribution
evidence. No owner-approved operational connection or grant was verified.

## A–D. Source inventory and discovery decision

Portal runtime source baseline: `ce6db3fe13bb40dea03a7717b33733520214f553`,
retained by the Portal-hosted MAX-SIM commit
`fb7f92d2424a78ff6258f68df0db9397b02c41a5`. Factory baseline:
`33d27f7e5262e2c090b3bd29d9d20b769e063f2d`. Searches covered the tracked
Worker, Portal UI, API gateway, services and contracts, as well as the Factory
runtime and its tests. No separate BEEMAX repository or approved connection was
present in the connected workspace. Findings are scoped to those sources.

| Interface | Owner and implementation | Factory relevance |
| --- | --- | --- |
| [BEEMAX console](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/bemax-console.ts), [chat path](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/bemax-runtime.ts), [reasoning runtime](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/bemax/runtime/engine.ts) | Portal staff identity owns the turn; `handleBemaxChat` constructs `BemaxRuntime` with a routed reasoner. `process` reasons over bounded input and memory and returns response text and evidence. The console tool endpoint only allowlists `max-sim.latest`, a recorded sports scenario lookup. | Chat output and sports scenario readback do not dispatch manufacturing or reconcile Python jobs. |
| [Model gateway](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/beemax-model-gateway.ts), [model service](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/services/beemax-model/serve/server.py) | A private gateway routes approved `/infer` and `/health` calls. The model server also has inference/chat surfaces and lineage/telemetry. | Model hosting is not an execution authority or Python Factory destination. No model endpoint was called. |
| [Tools registry](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/bemax/tools/registry.ts), [executor](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/bemax/tools/executor.ts) and [approval service](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/bemax/tools/approval-service.ts) | `BemaxToolRegistry` is explicit allowlisting. `ToolExecutor.execute` checks the stored request's actor and required approval, then fixes `actorId` and `operationId` in the tool context. | Reused as the local orchestration boundary. No production registry, route or role policy was changed. |
| [Governor commands](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/bemax-commands.ts#L128) | `bemaxCommandsApi` requires Governor identity, previews registered operations, and binds confirmation to the same actor's current proposal and snapshot. | No Python Factory handoff or result read is registered here. Confirmation inside Portal is not a Python Factory grant. |
| [Project panel](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/pages/src/pages/mission-control/components/ProjectPanel.tsx#L142), [project route](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/projects.ts#L175), [actor binding](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/wrangler.toml#L48), [actor](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/factory.ts#L62) | The human project panel invokes the Governor-owned project handoff. It creates a Portal product from a reviewed MAX-GAMES project, then schedules it through the private `FACTORY_ACTOR` Durable Object binding. The actor runs Portal's own stored product workflow; the project receipt can precede actor activation. | The existing path is not a direct BEEMAX tool call, proxy or Python adapter. Portal's project and workflow readbacks identify Portal products/runs. They do not submit to or retrieve Python Factory jobs. |
| [Gateway runtime](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/services/api-gateway/src/routes/runtime.ts), [gateway event API](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/services/api-gateway/src/routes/events.ts), [MAX-CORE replay](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/max-core/simulation/engine.ts) | Runtime/ICV status and event publication primitives; history GET is unavailable on the inspected routes. MAX-CORE replays logical transitions. | None is an owner-scoped Factory submission or artifact readback. No event bus, replay engine or orchestration runtime was duplicated. |
| [Factory runtime](../src/factory/runtime/local.py), [authorization](../src/factory/runtime/authorization.py), [readiness](../src/factory/runtime/readiness.py), [ICV seam](../src/factory/runtime/portal_icv.py), [completion](../src/factory/runtime/distribution.py), [MAX-SIM](../src/factory/runtime/sim_distribution.py) | `LocalFactory.plan/run` already dispatch trusted templates and per-action grants. Runtime writes the report, audit, manifest, stage outcomes, Gate A and artifact digests. Portal ICV result correlation handles review-only drafts; it does not claim execution. | The real destination is the Python Factory process. Missing pieces were an authorized, correlated request inbox and an owner-scoped status/result contract, not manufacturing or qualification engines. |

## E–H. Local contract, qualification and governance

The [Factory inbox](../src/factory/runtime/bemax_interop.py) implements
`submit`, `status` and `result` with protocol version 1 and an internal
`run_next` worker entry. BEEMAX's tool supplies request and actor identity
from the existing execution context. The envelope additionally carries
correlation, product/version, approved scaffold/tier/target, grant reference,
bounded scope, ICV assignment requirements, acceptance criteria and
idempotency key. V1 permits the registered local acceptance vectors and
Gate A, one local target, release version 1, and no external ICV assignment.
Requests asking for other execution scope are refused.

The Factory trusts the peer identity supplied by the bound host, never the
request body. A configured resolver binds the entire immutable request hash
to a preselected synthetic job and the existing provider. `check_provider`
validates separate submission, start, status, result and optional simulation
decisions; `LocalFactory` independently checks every execution stage with
its own built-in handler identity. Portal's [existing Governor product grant](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/factory-authority.ts)
is an authority over its own product workflow. Its product fence is not the
connector for the Factory's scoped provider request. Fixtures supply no
operational permission. No external ICV was assigned or impersonated.

An identical request returns the existing receipt without dispatching
another job; divergent inputs or key/job reuse are refused. The returned
job state is explicit. Completed readback rechecks report, audit, manifest,
Gate A and artifact digests and preserves exact request/job/correlation IDs,
product identity, stage events, authority references and timestamps. Status
and result require fresh grants; wrong owners, job IDs and correlations
receive a non-disclosing refusal. Audit progress is available after the
local runtime seals its report. The single-process inbox is intentionally not
a durable distributed queue. Restart refuses an existing workspace; an
owner-approved durable ledger and authenticated readback are required before
operation. Timeout does not automatically retry or imply cancellation.

The local trace starts at `fixture-submit-v1` /
`fixture-correlation-v1` and job `synthetic-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`.
The actual `ToolExecutor` first observes pending approval, then invokes
the adapter using a fixture-approved record. The independent Python process
acknowledges acceptance and later exposes its completed evidence. The optional
existing MAX-SIM adapter verifies a separately signed local outcome bound to
that exact manifest and returns `GATE_B_SIM_PASSED` with receipt, detached
signature and pinned test-public-key references. `Gate B-EXT` stays blocked.
A simulated publication is never external distribution and gives no AUTH-4.

The [Factory tests](../tests/test_bemax_interop.py) cover missing, denied,
expired and revoked grants, wrong caller, scope expansion, duplicate and
replayed attempts, unknown jobs, unauthorized or wrong-correlation readback,
tampered artifact, missing audit and partial stage failure. The Portal local
runner also rejects mismatched receipts, transport timeouts and retrieval
failures. The exported evidence can be checked without executing the product.

## I–P. Operational handoff

| Responsible authority | Exact dependency |
| --- | --- |
| BEEMAX tool owner and Portal environment owner | Approve explicit tool registration and private nonproduction caller/address, trusted actor attribution, deadlines, idempotency and readback. Approve a bounded durable inbox and result custody before operational use. |
| Governor, manufacturing authority owner and Factory environment owner | Supply the existing provider's scoped binding and signed approval/grant references for exact request, job, principal, executor, actions and workspace. Demonstrate expiry/revocation without fallback, including readback. |
| ICVS operator and environment owner | If external ICV work is requested, verify authentic registry identity and the private assignment/lease, scope and attributable readback. None is needed for this local built-in scaffold. |
| MAX-SIM/destination owners and AUTH-4 issuer | Approve any operational SIM receipt trust binding independently. For Gate B-EXT, separately select an approved destination, verify the actual outcome and obtain applicable AUTH-4 before any real distribution. |

The next critical dependency is the joint owner-approved **private transport
and existing-authority binding for one nonproduction job**. The local files
do not activate such a binding. The [existing approval register](operational-integration-001-approvals.md)
remains operative. No live deployment, operational grant, private ICV
activation, external distribution, credential acquisition, migration, push,
merge, publication or production execution occurred.
