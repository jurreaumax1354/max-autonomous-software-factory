<!-- coderabbit-ai-generated:v1 -->

# Operational Integration 001 — BEEMAX and Portal-OS1

**Workstream A: BLOCKED for the Python Factory handoff.** The Founder authorized
this integration track. No owner-approved nonproduction connection or
Governor authorization record for the Python Factory was verified. The
checked-out Portal source identifies a working command and review design;
it does not supply the missing cross-system destination contract.

## Source-backed boundary and ownership

Portal revision `ce6db3fe13bb40dea03a7717b33733520214f553` binds
`max-portal` to the [Portal-OS1 Worker entry point](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/wrangler.toml#L1).
The Worker owns the [BEEMAX console dispatch](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/bemax-console.ts#L13).
Repository ownership is attributable to `jurreaumax1354/max-portal`.
Neither that account nor the Worker config appoints a named BEEMAX operator,
environment owner, or Governor. The separate [Portal appointment packet](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/docs/architecture/audits/MAX-COGNITIVE-RUNTIME-INTEGRATION-003-APPOINTMENT-PACKET.md#L14)
does not record those appointments for this trial. No owner approval,
named principal, host, or grant for this integration was present in the supplied
workspace inputs.

| Surface | Observed contract and evidence | Python Factory implication |
| --- | --- | --- |
| [BEEMAX command routes](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/bemax-commands.ts#L128) | Governor-only POST preview takes a single command string. Supported writes create a five-minute proposal. Execute takes the same actor's `proposalId` and explicit confirmation; checks pending status, expiry, stored input and current snapshot; completed proposals replay the stored operation result. The allowlist does not include the separate project-to-Factory handoff. | A confirmed or replayed Portal operation does not constitute a scoped Python Factory manufacturing decision. |
| [Portal project handoff](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/projects.ts#L175) | Governor project endpoint, requiring an idempotency key. Only `name` and `description` are accepted for a completed, owned MAX-GAMES project with matching review evidence. Records the Portal product and its grant, calls `FACTORY_ACTOR` with `{productId}` and returns `projectId`, `productId` and `replayed`. The response can be returned even if actor activation is left to reconciliation. | [The configured destination](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/wrangler.toml#L48) is the internal `ProductFactoryActor` Durable Object. It is not this repository's Python Factory, and its receipt does not prove Factory execution. |
| [Project readback and detail](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/projects.ts#L15) | Governor and actor-scoped query reads the Portal project and stored steps, events and Portal product linkage. | No Python job identity, executor, grant, tier, artifact digest or execution result is returned. |
| [Portal Factory grant](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/factory-authority.ts#L5) | Portal product grant records its issuing Governor session; rechecks role, expiry and revocation. | Product authority has no lossless mapping to the Python [authorization boundary](../src/factory/runtime/authorization.py), which requires exact job, project, principal, executor, action, workspace and normalized decision evidence. |

The Python runtime requires a caller-supplied preselected synthetic job ID in
provider mode and rechecks authorization at each protected action. There is no
approved BEEMAX service identity or equivalent provider dispatch in that
runtime. Implementing a client for the Portal actor, treating an idempotency
receipt as status, or guessing a wire contract would cross the ownership and
authorization boundary. No BEEMAX adapter or fallback fixture was added.

## Owner return and verification

1. **BEEMAX operator and Portal environment owner:** return their verified
   appointment and approval references; an isolated host and peer identity;
   the approved versioned command and status/readback bindings whose destination
   is the Python Factory; and supported deadlines, idempotency and uncertain
   effect reconciliation. Confirm which fields carry the command/proposal,
   Portal project/product, immutable objective and digest, tier, target,
   preselected Python job, assigned executor, and output audit/manifest/digest
   references. If those interfaces do not yet exist, identify their owning
   maintainers and review the actual provider change separately.
2. **Actual Governor and manufacturing authorization owner:** return the
   authorized subject, issuer/audience, approved zero-spend synthetic scope
   (including exact job, executor, action, resource and workspace), bounded
   validity, revocation procedure and authoritative evidence location. The
   existing [approval packet](e2e-007-provider-approval.md) records the detailed
   requirements. Do not send credentials.
3. **After approvals and interface verification:** capture the accepted receipt,
   attributable running/terminal status and the exact completed audit/manifest
   (or failed/blocked outcome). Challenge duplicate handoff, mismatched identity,
   objective and job, explicit denial, expiry/revocation, and uncertain or late
   responses; demonstrate no new protected effect and reconcile by the approved
   readback. Readback does not establish further write authority.

**Local evidence:** all four existing
[provider boundary tests](../tests/test_provider_boundary.py) passed with
synthetic decisions, including scoped audit, denied work and independent
continuation, expiry/revocation and no fallback. They do not exercise BEEMAX,
handoff correlation, executor or completion readback. Live cases are blocked
by the missing interface, named owner approvals and actual scoped grant.
No Portal or BEEMAX route was invoked.
