<!-- coderabbit-ai-generated:v1 -->

# Authorization architecture

**Status: DOCUMENTED_ONLY.** The gate responsibilities and restrictions are
from the Founder request. The transition and enforcement design below is
proposed, pending reconciliation with the full MAX-FACTORY-AUTH-001 v1.0 if
one is supplied. No authorization service, enforcement, audit store or
external integration is operational.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:8283cfb13386d7016eed02b117365277c16aac367505dab7612db1415b67ace0 -->

## Authorization lifecycle and decisions

The Founder request specifies the lifecycle states below; this transition table
is a proposed reconciliation pending the full MAX-FACTORY-AUTH-001 directive.
Lifecycle state is separate from the existing `AuthorizationDecision` values
`authorized`, `denied`, `blocked` and `revision_required`. A blocked
approval remains PENDING_APPROVAL; a blocked active grant is SUSPENDED. An
approval decision recorded as `authorized` moves the record to AUTHORIZED;
it is not an active executable permission. Only the separate activation checks
move it to ACTIVE.

Each transition records authorization ID and version, prior/new state, actor
or triggering clock, timestamp, reason, scope, decision/evidence references and
outcome in append-only audit history. Authority means an identity with the
specific approved authority; the Founder has not appointed roles or delegated
revocation power in this package. Unspecified transitions are not permitted in
this proposed model.

| Transition | Trigger and required authority | Audit and enforcement consequence |
| --- | --- | --- |
| PROPOSED → PENDING_APPROVAL | A permitted requester submits a complete scoped proposal for review. | Record submission and evidence IDs; execution remains denied. |
| PENDING_APPROVAL → AUTHORIZED | An authorized approver records an `authorized` decision after evidence and scope review. | Record decision and issuer; still no executable permission. |
| PENDING_APPROVAL → DENIED | An authorized approver records `denied`. | Record reason and decision; deny execution; terminal for this record. |
| PENDING_APPROVAL → REVISION_REQUIRED | An authorized approver requests changes. | Record requested revision; deny execution. |
| REVISION_REQUIRED → PROPOSED | A permitted requester revises the proposal. | Record changed version and linkage; no execution. Resubmission requires review. |
| AUTHORIZED → ACTIVE | An authorized activation mechanism verifies effective time, unexpired/unrevoked grant, matching scope, evidence, prerequisites and executor identity. | Record activation and checks; only scoped actions may proceed. |
| AUTHORIZED or ACTIVE → SUSPENDED | An authorized controller detects missing prerequisites, security failure, exhausted limit, unclear scope, or another approved suspension condition. | Record reason and affected scope; deny affected actions and isolate running work. |
| SUSPENDED → ACTIVE | Authorized controller verifies the suspension resolved, the same approval is still valid, and all activation checks pass. | Record revalidation and resume only the same scope; material changes require a new proposal and review. |
| Any nonterminal state → REVOKED | A verified principal with applicable revocation authority revokes it. | Record actor, reason and timestamp; immediately deny affected operations and stop or isolate running tasks. |
| Any nonterminal state → EXPIRED | Effective expiry is reached, or an explicitly approved validity condition expires. | Record expiry trigger/time; immediately deny affected operations and stop or isolate running tasks. |

DENIED, REVOKED and EXPIRED are terminal for that record. A later request uses
a new linked proposal and decision, not silent reactivation. PROPOSED,
PENDING_APPROVAL and REVISION_REQUIRED never confer permission. If a review
returns `blocked`, record the decision and reason while remaining pending;
if revalidation of an active grant fails, suspend it. Ordinary work inside an
ACTIVE scope does not require repeated Founder approval. A material change to
scope, authority or limits needs an authorized review; no executor may
self-expand its grant.

## Effective time, expiry and revocation

Represent effective and expiry instants in UTC and evaluate a grant only when
`effectiveAt <= now < expiresAt`, when an expiry exists. A missing expiry is
not evidence of perpetual permission: an explicitly approved validity rule
must resolve it, otherwise block. Verify the revoker's scoped authority and
record revocation reason and timestamp. Expiry and revocation take effect
immediately in the authorization view, invalidating affected caches, leases
and subsequent task/action checks. Running tasks must stop or isolate safely;
independent tasks may continue only when their own authorization and
dependencies remain valid. Previously completed external effects cannot be
assumed reversible.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:9279f80d974dbb776f16dd6b1d892a47e8d1e9c1b9028bac85206434142bd609 -->

Maintain immutable historical decisions, evidence and events. If audit storage
is unavailable, deny new protected actions; revocation, expiry and emergency
containment must still fail closed immediately. Record to a separate durable
channel when available and reconcile it when audit storage recovers. If no
durable channel is available, keep affected work blocked and treat traceability
as unresolved until the event can be recorded and reviewed; do not claim that
an unrecorded event has been durably preserved.

<!-- /coderabbit-ai-generated:v1 -->

## Restrictive resource enforcement

Unspecified or ambiguous resource permission is denied; no local example
authorizes a real allocation. AUTH-1 and AUTH-2 manufacturing permission does
not grant AUTH-3 spending, credentials or external changes. Apply the scope,
tier, time, actor and dependency checks before tasks and protected actions.

| Resource | Required scope and boundary |
| --- | --- |
| Monetary spending | Explicit AUTH-3 permission, approved ceiling and tracked cumulative commitments; a zero example permits no spending. Reserve and account for concurrent spend atomically in the future implementation. |
| Compute and build capacity | Explicit permitted environments, units, quotas, time window and concurrency; stop affected work when a limit is exceeded. External capacity requires applicable AUTH-3. |
| Storage | Explicit locations, access mode, quota and retention; external services require applicable AUTH-3. |
| External services and APIs | Specific service, targets, actions and limits under AUTH-3; no activation or external schema/database changes without explicit scope. |
| Credentials and signing resources | Specific identities and actions under AUTH-3, with limited secret access and no secret values in authorization or audit records. |
| Cloud and production infrastructure | Specific resources and actions under AUTH-3; production deployment also requires AUTH-4 for its target and operation. |

No cost, compute, storage or waiver value is selected here. The four reserved
Founder decisions remain pending. Platform policies and completion evidence
are not replaced by resource permission.


<!-- /coderabbit-ai-generated:v1 -->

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

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:bcb327a59a516179e397109a7bd25017c45a82ca68fff2448fd010f32aba627f -->

## Task checks and separation from completion

Before each task, BEMAX's proposed enforcement boundary authenticates the
executor, identifies each scoped ICV, and checks ACTIVE applicable gates,
Factory/project/job and repository ownership, tier, target, allowed and
prohibited actions, resource limits, dependencies, expiry and revocation.
Record the check and outcome; block or isolate a task if it fails. Recheck
before protected actions and while long-running tasks execute. A blocked task
must not cause independent work to stop when that work's own scope,
authorization and dependencies remain valid.

The logical sequence for manufacturing is demonstrated AUTH-0 readiness,
scoped AUTH-1 approval and AUTH-2 activation, each with its own applicable
activation checks. AUTH-3 is separately required before applicable external
resource, credential or spending actions; AUTH-4 is separately required before
specified distribution, deployment or publication. Neither follows
automatically from manufacturing authorization or a completion gate. Gate A
evaluates product-complete evidence; Gate B evaluates destination-specific
distribution-complete evidence. AUTH-4 may be considered independently, but
applicable completion prerequisites and actual destination outcomes remain
separate requirements. Upload alone does not prove publication.

## Integration across the Factory

<!-- /coderabbit-ai-generated:v1 -->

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
