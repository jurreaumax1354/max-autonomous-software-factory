<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:11a6be85c6974634cd6b8f1c9166c389249542b4f7e6cb814677dcc14f126e51 -->

# Kernel contracts: authorization and qualification

**Status: DOCUMENTED_ONLY.** This is a proposed internal design, not a
production API, schema or Kernel implementation. The following Founder-supplied
starting contract is reproduced without adding permissions or changing fields:



<!-- /coderabbit-ai-generated:v1 -->

```typescript
export type AuthorizationGate =
  | "AUTH_0"
  | "AUTH_1"
  | "AUTH_2"
  | "AUTH_3"
  | "AUTH_4";

export type AuthorizationDecision =
  | "authorized"
  | "denied"
  | "blocked"
  | "revision_required";

export interface ManufacturingAuthorization {
  id: string;
  projectId: string;
  jobId?: string;
  gate: AuthorizationGate;
  decision: AuthorizationDecision;
  authorizedBy: string;
  scope: {
    repositories: string[];
    targets: string[];
    permittedActions: string[];
    maxSpendUSD: number;
  };
  issuedAt: string;
  expiresAt?: string;
  evidenceReferences: string[];
}
```

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:85f8e0d30e3c375b9602afb087d0212f19311b8ae464c67aecfbe0ab6bc98b95 -->

## Recommended enforcement interfaces

These are conceptual interfaces for later design, not added external APIs:

```text
AuthorizationEnforcer.check(actor, gate, projectOrFactoryContext, job,
  repository, target, action, resource, requestedSpend, atTime)
  -> allow | deny | blocked, with decision IDs and reasons
AuthorizationAudit.record(attempt, authorization IDs, scope, outcome, time)
  -> durable audit reference
```

Check applicable gates and scope before protected operations and create
traceable execution records for attempts and outcomes. The enforcement result
is not one of the persistent decision enum values. The
[architecture](authorization-architecture.md) describes proposed validation,
revocation, decision transitions and privilege boundaries.

## Contract review and unresolved design

- AUTH-0 is Factory-wide, while the starting interface requires `projectId`.
  Define an explicitly authorized Factory context or a compatible contract
  revision during Kernel design; do not fabricate a project ID or treat an
  unscoped record as a grant. Until resolved, an ambiguous readiness grant
  cannot authorize execution.
- `authorizedBy` must resolve to an authenticated identity authorized to make
  the particular decision, including non-grant decisions; do not infer issuer
  authority from the field alone. Separate decision maker from executor.
- `jobId` is optional; its absence must not silently authorize every job.
  Require an explicitly approved project-wide scope and validate it for the
  concrete action. Empty or ambiguous scope sets grant no access in that
  dimension; an action that does not involve a repository still needs an
  explicitly valid scope for its actual target and action.
- A `number` alone does not define valid monetary values, precision,
  cumulative commitments or atomic reservation. Reject invalid, negative and
  non-finite values; design exact currency/precision, spending-window and
  concurrency semantics before enabling spending. A zero example grants no
  spending and is not a universal budget. AUTH-1's product budget does not
  itself create AUTH-3 spending authority.
- `expiresAt` is optional. Missing expiry is not evidence of indefinite
  authority: apply an explicitly approved validity policy, and block if none
  resolves validity. Revocation, effective validity, issuer authentication,
  policy version, decision history and resource-specific scope need explicit
  representation and audit. These are recommendations, not silently added
  permissions. Recheck current validity before protected actions.
- Evidence references need integrity, access and provenance checks; they are
  not proof of operational readiness by themselves. AUTH-0 needs demonstrated
  capability evidence, not a registry entry. No secrets belong in records.
- Protect decisions from replacement and executor modification; record denial,
  revocation, changes and outcomes. Resolve the time-of-check/time-of-use gap
  and simultaneous spend/usage limits before real external actions.

## Existing qualification and completion foundations

Authorization is additive to the seven required shared concepts:
`QualificationRequirement`, `PlatformQualificationProfile`,
`QualificationEvidence`, `QualificationResult`, `GameplayQualification`,
`ProductCompletionGate` and `DistributionCompletionGate`. Their current
mappings and missing named definitions are recorded in the
[discovery report](../governance/discovery-reconciliation-report.md).
None is replaced by this document.


<!-- /coderabbit-ai-generated:v1 -->
