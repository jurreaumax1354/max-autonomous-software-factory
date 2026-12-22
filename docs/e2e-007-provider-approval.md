<!-- coderabbit-ai-generated:v1 -->

# E2E-007 — Portal provider approval packets (WS-A/B/C)

**Verdict: BLOCKED for operational execution; approval packets ready.**
Factory baseline: `01a2e1680ef06e7754cd55cf3a9a1933a81e81b0`.
Portal evidence is pinned to `ce6db3fe13bb40dea03a7717b33733520214f553`.
These requests describe proposed nonproduction trials. They do not appoint
anyone, approve a connection, or authorize a grant or action.

## Owner and authority register

| Authority | Verified owner or role | Named approval still required |
| --- | --- | --- |
| Factory program | MAX Founder, per E2E-007 | Designate the responsible subjects below or identify their existing appointment references. |
| Portal isolated environment | Portal-OS1 environment owner role | Name the person who can attest and approve the isolated environment, trust binding and teardown. The related [appointment packet](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/docs/architecture/audits/MAX-COGNITIVE-RUNTIME-INTEGRATION-003-APPOINTMENT-PACKET.md#L14) explicitly leaves it open. |
| Governor and manufacturing authorization | Governor role; Portal-OS1 Worker owns the observed product grant implementation | Name the verified Governor subject and delegation scope, and identify the manufacturing grant owner with authority to approve the Python Factory scope. [Governance inventory](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/docs/architecture/MAX-FOUNDATION-006.md#L103) lists subject/delegation mapping as open. |
| BE-MAX handoff | Portal-OS1 Worker implements BE-MAX command routes | Name the BE-MAX operator authorized to approve the Factory command, handoff and result contract. Environment owner and Governor approvals are separate. |
| ICVS and private executor | Portal-OS1 Worker / ICVS implements registry and private executor entry | Name the ICVS/kernel operator who controls the binding and executor; obtain environment owner access approval and Governor assignment approval. |
| Trial evidence | Environment owner, operator, custodian and independent witness roles | Appoint the custodian/witness and name stop contacts. The [related Portal trial](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/docs/architecture/audits/MAX-COGNITIVE-RUNTIME-INTEGRATION-004-TRIAL-AUTHORIZATION.md#L22) has no default nominees and is not approval for this Factory. |

`jurreaumax1354` identifies the repositories' account, not a verified
environment approver or Governor session. No named operational appointment was
established from the inspected records. A role string, development bootstrap
identity or source commit author cannot establish appointment.

## Common approval record

MAX should return a signed decision reference, plus each approved operator,
Governor, environment owner, witness and custodian (subject identifiers,
scope and appointment references; **no secrets**). Each owner must approve
a pinned provider build/contract version, isolated tenant and host,
transport/peer and issuer/audience, zero spending, synthetic data only,
UTC start and expiry, resource ceilings, kill/revocation channel, permitted
actions and explicit exclusions, audit access/retention and cleanup receipt.
Request only an owner-provided invocation method. If no supported interface
exists, record that outcome; do not bridge through database reads, deploy
a substitute, or reinterpret a fixture as authority.

## WS-A — Action-scoped authorization

**Source:** [Portal grant and fence](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/factory-authority.ts#L7)
uses an internal D1 product grant bound to the issuing Governor session and
checks expiry, revocation and role. Its product-level boolean does not
settle Python Factory action scope. Existing Factory target:
[`AuthorizationProviderV1`](../src/factory/runtime/authorization.py).

**Approval request:** Governor and manufacturing authority owner must identify
the supported issue/decision/revoke methods and authorize one preselected
synthetic job and project, verified principal and executor, canonical disposable
workspace, exact local actions, and limits for time/compute/storage. Explicitly
deny paid resources, external mutations, deployment, publication and
credential access. The environment owner must confirm those restrictions in
the chosen host, rather than trusting a budget flag alone.

**Adapter and test checklist, after approval:**

1. Pin the provider identity. Map version, job/project, principal, executor,
   action and workspace into the real decision interface. Require a matching
   decision/evidence ID, active local-only zero-spend scope, current UTC
   effective/expiry times and live revocation. Enforce approved resource ceilings;
   hold if the provider/host cannot demonstrate them.
2. Authorized issuer creates one scoped grant using its documented test
   procedure; read it back with the decision, actor and issuance reference.
   Execute one approved local action and reconcile both audit records.
3. Present wrong executor/subject, job, action and workspace, future and
   expired grants, and an unavailable connector. Require a deny or blocked
   status before a protected action and no fallback. Record redacted decisions
   and proof of no protected effect.
4. Authorized revoker uses the approved revocation method, records reason and
   UTC time, and reads back the original grant lineage. Repeat the same action
   with the revoked grant; it must fail before execution. Check revocation
   during a bounded job and reconcile affected tasks without auto-resume.
   Revoke any remaining test access and record teardown.

**Unblocks:** a verified per-action provider connector for WS-B/C and a scoped
Factory run. No actual grant issuance or revocation method is confirmed for
that cross-system scope; the owner must supply it.

## WS-B — Governor-approved BE-MAX handoff

**Source:** [command preview/execute](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/bemax-commands.ts#L128)
requires Governor authority, and writes require a confirmed, unexpired
proposal from the same actor. [Portal project handoff](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/projects.ts#L175)
consumes an owned and approved MAX-GAMES project and starts Portal's actor;
it does not dispatch a Python Factory objective.

**Approval request:** BE-MAX operator and Portal environment owner must
approve the versioned handoff and status/result readback for this Factory;
the Governor must approve the bounded command and its objective. Pin job
correlation, command cancellation/revocation, idempotency, deadline, identity
and evidence. Do not use the Portal actor as a substitute.

**Adapter and test checklist, after approval:**

1. Pin approved command, response schema and status reader. Bind proposal ID,
   actor, Portal project, objective digest, idempotency key and preselected
   Factory job to the same WS-A authorization. An accepted handoff is not a
   completed job.
2. In the isolated host, preview and confirm the one approved write; verify the
   same authorized actor and proposal scope. Reconcile accepted/running to
   terminal success/failed/blocked using documented status readback. Retain
   receipt and final outcome/evidence references for that exact job.
3. Exercise duplicate delivery, changed objective under the same key,
   wrong actor, expiry/revocation, late responses and one controlled failure.
   Reconcile uncertain effects via readback; do not retry execution without
   evidence of no effect and owner approval of retry. Verify no second job
   and no completion claim from dispatch alone.

**Unblocks:** verified orchestration and result reporting for the Factory;
no approved Python Factory handoff or reader was supplied.

## WS-C — Private ICV assignment and execution

**Source:** [Governor registry](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/icv-registry.ts#L45)
and [private executor handler](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/project-icv-gateway.ts#L20).
The Worker-private `PROJECT_ICV_EXECUTOR` uses `POST /execute` and the
step ID as idempotency key. It binds project, step, workflow, assignment,
ICV identity, capability, task, reviewed inputs, lease and current authority.

**Approval request:** ICVS/kernel operator and environment owner must attest
the private binding, service principal/audience, pinned inert executor,
lease/deadline, removal procedure and audit scope under the [host contract](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/docs/architecture/audits/MAX-COGNITIVE-RUNTIME-INTEGRATION-003-HOST-CONTRACT.md#L7).
Governor must approve one synthetic assignment for a real eligible ICV,
bound to the WS-A grant and WS-B job.

**Adapter and test checklist, after approval:**

1. Read the scoped registry with approved authority; correlate active identity,
   role and capability with the assignment and allowed reviewed dependencies.
   Confirm no inference, paid resources, production access or network egress.
2. The approved host submits only the scoped assignment. Validate binding
   identity, lease, request digest and exact IDs in the receipt. Correlate
   status, summary/results and evidence to the Factory job, and obtain the
   required review before any downstream promotion.
3. Check a wrong/inactive identity, mismatched assignment, invalid dependency,
   expired lease and revoked authority; each must deny without executor
   effects. Reconcile a duplicate by matching stored receipt lineage and
   request digest; an uncertain effect stays blocked pending review. Record
   redacted decision, audit/result references and teardown.

**Unblocks:** attributable ICV execution evidence and the integrated trial.
No private binding was accessed and no operational test ran.
