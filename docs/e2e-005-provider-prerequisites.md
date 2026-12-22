<!-- coderabbit-ai-generated:v1 -->

# E2E-005: owner prerequisites for WS-A, WS-B and WS-C

**Verdicts: WS-A BLOCKED · WS-B BLOCKED · WS-C BLOCKED.** The Factory's
accepted E2E-004 commit is `90fa62ed4f00775441d42c9bb60d7b5c6884dc8b`.
Operational source was reviewed in `jurreaumax1354/max-portal` at
`ce6db3fe13bb40dea03a7717b33733520214f553`. No owner-approved test environment, trusted binding or
connection instructions appeared in the staged inputs, connected knowledge,
registered services or MCP resources. The owning systems are identified in
source; individual authorities and delegation have not been verified.

## WS-A — Governor authority and Factory grant scope

Portal-OS1 Worker owns its D1 product grant and audit records. Its
[Governor grant and session checks](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/factory-authority.ts#L7) are internal: the product grant records the issuing Governor
session; checks evaluate current session expiry, revocation and Governor
configuration. This establishes Portal product authority only. The Factory
must not turn that boolean into an action or workspace grant.

**Owner action:** the Portal-OS1 environment owner and authorized Governor
must approve an isolated nonproduction host, authenticated caller/issuer,
trust and revocation channels, and a supported grant lookup or decision
interface with version and audit references. The manufacturing authorization
owner must supply or approve the action scope and synthetic issuance and
revocation procedure. No procedure for that scope was found.

**Binding requirements:** the existing Factory
[authorization boundary](../src/factory/runtime/authorization.py) requires an
exact versioned request for the preselected job and project, authenticated
principal and executor, permitted local action and canonical disposable
workspace. The decision must correlate those fields to the approved provider,
stable decision ID and evidence reference, active status, effective UTC time
window, current revocation state and local-only zero-spend grant. Owner must
provide the allowed action list and resource caps; do not infer new grants or
reset expirations. The connector must evaluate live authority for each action;
a callback, HTTP success or an unbound local fixture cannot establish authority.

**Qualification outstanding:** exercise the approved real interface with
positive authorization for the exact scope, plus wrong subject/action/resource,
future, expired, revoked, and unavailable cases. Correlate redacted provider
evidence with the Factory audit, and verify no local fallback.

## WS-B — BE-MAX handoff and result correlation

Portal-OS1 Worker owns the [BE-MAX commands](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/bemax-commands.ts#L128). The Governor-scoped command flow records
a bounded proposal for writes, then requires explicit confirmation, the same
actor and a valid unexpired proposal. The [BE-MAX result shape](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/bemax-commands.ts#L228) contains the underlying
status and body plus a replay indicator, not a Factory completion receipt.
The separate [Portal project handoff](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/projects.ts#L175) consumes an owned, completed, approved MAX-GAMES
project and returns Portal project and product IDs and replay status after
Portal intake. It uses an idempotency key and may trigger the Portal actor;
it does not hand off a Python Factory objective or prove one ran.

**Owner action:** the BE-MAX and Portal-OS1 environment owners must approve a
nonproduction command/handoff to this Factory, with a versioned objective and
result contract and explicit Governor authorization. Pin the source revision,
service principal, audience, synthetic tenant, deadline, cancellation and
revocation behavior. No production route or Portal intake alias may be used
as a substitute.

**Binding and qualification outstanding:** correlate the confirmed proposal,
Portal project ID, authorized handoff receipt/idempotency key and preselected
Factory job ID. The handoff response must distinguish accepted, running,
blocked and terminal dispositions; feedback should correlate an outcome and
audit reference to the same job. Check duplicate dispatch prevention, stale
or mismatched response rejection, and a readback of the final scoped result.
These are acceptance requirements for owner approval, not an existing API.

## WS-C — ICV identity, scope and private execution

Portal-OS1 Worker / ICVS owns the [ICV registry](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/icv-registry.ts#L45). Read access requires Governor
authority; registry metadata alone does not prove live execution. The
[private ICV gate and request](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/project-icv-gateway.ts#L20) expects a Worker-private `PROJECT_ICV_EXECUTOR` binding with
`POST /execute` and a step ID idempotency key. The request ties project,
workflow, step, assignment, ICV, capability, task and reviewed inputs to the
running project, active registered default identity, lease, initiating
Governor session and accepted dependencies. The [execution and receipt handling](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/project-orchestration.ts#L94) validates
correlated response IDs and a reviewable summary/payload; a completed
operation receipt can be reused only with matching lineage and request
digest. Uncertain effects require reconciliation; no blind retry.

**Owner action:** the ICVS/kernel operator and environment owner must approve
the private binding and inert isolated executor under the [nonproduction host contract](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/docs/architecture/audits/MAX-COGNITIVE-RUNTIME-INTEGRATION-003-HOST-CONTRACT.md#L7), and the
Governor must approve a synthetic scoped assignment with its actual eligible
registry identity. Pin service identity, lease/audience/deadline, approved
capabilities, attribution and audit access. Workspace-local labels are not
ICV credentials or verified ICV identity. No private binding was accessed.

**Qualification outstanding:** verify the registered identity's active scope,
receipt attribution and evidence readback in the approved host. Check rejection
of foreign/inactive identities, unmatched assignments, invalid dependencies
and expired or revoked authority. Require reviewed results before downstream
promotion. Keep execution isolated from inference, billing and production.

## Evidence boundary

Source and existing tests identify implementation paths. This discovery did
not invoke any provider or private binding, create or exercise a grant, run
provider tests, or add a replacement adapter. The three operational tests
remain blocked until the respective owners supply the approved connection
and synthetic procedure. Use the
[existing integration evidence](operational-integration-evidence.md) for the
broader source map.
