<!-- coderabbit-ai-generated:v1 -->

# Operational integration 001 — ICVS and Project ICV

**WS-B: APPROVAL_PENDING.** Factory draft correlation is implemented and tested with synthetic input. The actual registry, Governor assignment and private executor were verified in source only. No active registry entry, nonproduction binding, issued assignment, successful execution or owner approval was verified.

## Existing owner and interface

The Portal-OS1 Worker owns the observed registry and dispatch. The ICVS/kernel operator controls executor capability; the Portal environment owner controls the private binding and isolated environment; the applicable Governor controls project start and synthetic assignment authority. The [appointment packet](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/docs/architecture/audits/MAX-COGNITIVE-RUNTIME-INTEGRATION-003-APPOINTMENT-PACKET.md#L7-L18) records open appointments and expressly excludes implied access. No local evidence established named appointees or accepted access for this Factory; the Founder directive approves the track.

- The [registry routes](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/icv-registry.ts#L45-L66) require a Governor identity. Registry permissions, memory scopes, and tool access are recorded metadata; they do not grant capability. The [seed](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/d1/runtime-icv-seed.sql#L2-L4) records these candidate IDs:

  | Portal candidate | Capability | Source declaration | Live selection / assignment |
  | --- | --- | --- | --- |
  | `analysis-icv` | `analysis` | Inactive seed; supervisor `bemax`; `read` | Unverified / none |
  | `writer-icv` | `writing` | Inactive seed; supervisor `bemax`; `read` | Unverified / none |
  | `review-icv` | `review` | Inactive seed; supervisor `bemax`; `read` | Unverified / none |

  `research` uses a [different bound source path](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/project-orchestration.ts#L55-L71) and is not a Project ICV executor target.

- The [Governor project-start path](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/projects.ts#L126-L162) checks the requesting actor, state, registry and binding; the internal [claim and assignment path](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/project-orchestration.ts#L112-L135) binds the active lease, step, workflow, assignment, ICV identity and capability. A Portal assignment is not a Factory authorization grant.
- `PROJECT_ICV_EXECUTOR` is an internal service binding. Its [dispatch contract](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/project-orchestration.ts#L73-L109) binds the Portal project, step, workflow, assignment, ICV, capability, task and reviewed inputs; the step ID is the idempotency key. It handles uncertainty by reconciling the stored receipt, not by submitting a new project or key. The [embedded option](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/embedded-project-icv.ts#L25-L34) is likewise internal. The [checked-in Portal configuration](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/wrangler.toml#L18-L32) pertains to production, not approval or proof of a nonproduction binding. Do not send HTTP requests to a private service address or reuse production settings.
- [Gateway request checks](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/project-icv-gateway.ts#L16-L48) require matching active assignment, lease, permitted capability, Governor session if required and reviewed dependencies. [Storage checks](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/project-icv-gateway.ts#L95-L124) check the scope again and return a review-required draft. A draft is never a verified completion or tool action.

## Factory boundary and verification

[Portal ICV draft correlation](../src/factory/runtime/portal_icv.py) checks the pinned gateway result against the expected project, step, workflow, assignment, ICV identity, and configured provider/model. It also checks the capability/identity pair and explicit review-required output. It does not expose draft contents as execution evidence, verify a live lease, issue a grant, connect to a service, or mark a task complete. A missing workflow is rejected: the pinned gateway emits it even though an existing normal Portal dispatch branch tolerates its omission. No Portal consumer was changed. Only a trusted, authorized read path may supply the expected metadata and response. [Factory AuthorizationProviderV1](../src/factory/runtime/authorization.py) still governs each protected action; correlate its job, project, principal, executor, exact action and workspace separately.

[Four synthetic test cases](../tests/test_portal_icv.py) covered matching drafts, missing or cross-project/workflow/assignment/step/identity results, wrong capability and provider attribution, and denied or pending responses. Portal source also contains a [fixture-backed assignment-to-draft check](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/test/gateway.test.ts#L276-L334), read as source, not rerun or treated as live evidence. No owner ledger, Governor session, real expiry/revocation, or live result isolation was exercised in this package.

## Exact approval and connection request

| Authority | Required record or technical input |
| --- | --- |
| ICVS/kernel operator | Appointment and acceptance reference; candidate identity, active registry mapping, capability and permitted actions; isolated executor version and a pinned, non-billable or inert execution path; scoped assignment/result schema and evidence custodian. |
| Portal environment owner | Appointment reference; isolated Portal environment/version and service binding approval; approved caller and audience, access window, retention and teardown; owner-exposed authenticated assignment/result interface for this Factory or an owner-run readback procedure. No credentials in source or approval record. |
| Applicable Governor and Factory manufacturing authority owner | Approval reference for one synthetic Portal project/step/workflow/assignment and Factory job, principal, ICV executor, exact actions and disposable workspace; effective and expiry times, revocation operator and procedure, independent zero-spend and resource bounds, approved deny/expiry/revocation cases, immutable audit references. |

When owners return records, verify current authenticity, scope and invocation before any connection. Run one owner-approved assignment, reconcile pre-action Factory decisions with the exact Portal assignment, and capture the result and immutable evidence references. Probe approved foreign-project and foreign-ICV, expired/revoked and denied cases and confirm denial without a new dispatch or accepted output. Keep result review separate. No request was sent and no ICV was chosen or assigned.
