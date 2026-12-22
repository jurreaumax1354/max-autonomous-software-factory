<!-- coderabbit-ai-generated:v1 -->

# Authorization architecture

**Status: DOCUMENTED_ONLY.** The gate responsibilities and restrictions are
from the Founder request. The transition and enforcement design below is
proposed, pending reconciliation with the full MAX-FACTORY-AUTH-001 v1.0 if
one is supplied. No authorization service, enforcement, audit store or
external integration is operational.

## Decisions and proposed transitions

The starting contract's decision values are `authorized`, `denied`,
`blocked` and `revision_required`. Each is a recorded decision for one
gate and scope. An unissued record, expiry and revocation are separate effective
conditions, not invented members of that decision enum. Absence of an effective
grant never means authorized.

| Prior effective condition | Permitted next decision or condition | Required basis |
| --- | --- | --- |
| Unissued | authorized, denied, blocked or revision_required | A verified authorized decision maker evaluates gate evidence and scope; incomplete evidence cannot yield an effective grant. |
| blocked or revision_required | Any decision after a new evaluation | The responsible reviewer records the resolved blocker or revision and supporting evidence; no automatic pass. |
| denied | Any decision after a new authorized review | A new recorded review is required; an executor cannot override a denial. |
| authorized | A later authorized, denied, blocked or revision_required decision | A permitted decision maker issues a new auditable decision; changes do not silently broaden scope. |
| authorized | expired or revoked effective condition | Time or an authorized revocation makes the grant ineffective; preserve the original decision and record the event. |
| expired or revoked | Any decision after a new authorized review | A fresh grant with valid evidence is required for protected work to resume. |

This is a proposed transition model, not a claim that an unavailable directive
specifies these transitions. No ordinary in-scope task creates a new Founder
approval requirement. Denial, ambiguity, unavailable policy, missing evidence
or failed checks prevent the affected action.

## Persistent records and enforcement boundary

Persist append-only authorization decisions and audit events, linked by stable
IDs to the governing authority, scope version, actor, product/job where
applicable, gate, decision, time, evidence references and revocation or
supersession. Store references to evidence and credential resources, never
credential values. The eventual storage, access control and retention
implementation require approval and testing.

Before **every protected action**, the Kernel's proposed enforcement boundary
authenticates the actor, verifies gate authority, current decision, expiry,
revocation, prerequisite gates and evidence for the specific operation, and matches the
exact Factory or project/job context, repository, target, action and applicable
resource/spend scope. Readiness demonstrations or setup needed to establish
AUTH-0 require their own explicit applicable scoped permission; they do not
presume that AUTH-0 has already passed or grant manufacturing authority.
It must use current grants, not cached approval after revocation; long-running
work needs rechecks and cancellation/isolation when authority changes.
Unknown, conflicting or out-of-scope permissions block the affected action.
Record a traceable attempt, decision and outcome for every protected action;
if durable audit cannot be established, block the operation. No protected
action may be made effective by writing its own grant or audit success.

Grant changes and delegation require an authorized decision maker. Proposed
delegation must not exceed its grantor's scope, time or budget; executors may
not alter policy, bypass enforcement or self-expand permissions. Separate
decision maker identity from executor identity. Resolve conflicts conservatively:
an applicable explicit denial prevents that action. Time validity, issuer
verification, concurrent budget reservations and exact matching need tested
implementation; they are not delivered here. Expiry, revocation and changed
scope invalidate affected work but do not stop independent still-authorized
tasks.

## Integration across the Factory

| Boundary | Proposed authorization integration |
| --- | --- |
| BEMAX and ICVs | BEMAX plans and assigns only to identified, qualified executors; each protected execution checks the applicable gate and scope. AUTH-2 enables ordinary in-scope choices without repeated Founder approval. ICVs cannot grant themselves capabilities or permissions. |
| Kernel | Persist decisions/events, match scope before actions, track limits, stop or isolate affected work, and expose enforcement/audit interfaces. Existing `PermissionBoundary` and `AuditSink` are only protocols and do not implement these controls. |
| MAX-STANDARDS and MAX-QA | Qualification and evidence remain independent. Authorization to run a check is not a pass or compliance claim; checks requiring protected resources also need the applicable authorization. |
| Product repository qualification | Check identified product, owner and repository ownership for AUTH-1; repository creation or modification also requires explicit applicable action/repository scope. Qualification alone grants no permission. |
| Artifact Registry | A proposed registry would bind artifact and evidence references to project, job, build and authorization records. Reads/writes are subject to relevant scope; registration alone grants no publication or completion. No registry exists here. |
| MAX-BRIDGE and distribution adapters | A proposed bridge and the existing adapter protocol check AUTH-4 for the specified destination and action, plus AUTH-3 for applicable resources/spend; record actual responses as distribution evidence. No bridge or platform integration exists here. |
| Completion gates | Gate A and Gate B evaluate product and distribution evidence independently of AUTH-0–AUTH-4. Gate A does not grant AUTH-4; authorization does not satisfy either completion gate. Upload is not publication. |

The same checks apply to Micro, Standard, Advanced, Connected and
Enterprise/Immersive products. Tier changes scope and evidence needs, not the
existence of these controls. See [policy](../governance/manufacturing-authorization-policy.md)
and [contract design](kernel-contracts.md).
