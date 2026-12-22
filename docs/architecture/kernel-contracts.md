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

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:dfa32b249422c4b5cf60604ab8abc2719d6d99e0dcb6d30ae6dcc8a2221c2f93 -->

## Refined Factory-wide authorization context

This companion model is proposed documentation, not an implemented API or
schema and not a replacement for the Founder-supplied starting interface above.
It identifies fields required for a future compatible version:

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:61fe2946032329427c5e44fba3c88bdc57d17ecdf038918c36beee333a2627dc -->

```text
AuthorizationContext = {
  authorizationId: Identifier, authorizationVersion: Version,
  gate: AuthorizationGate, lifecycleState: LifecycleState,
  decision?: AuthorizationDecision, factoryId: Identifier,
  scopeKind: factory | project | job, projectId?: Identifier,
  manufacturingJobId?: Identifier, productOwnerId?: PrincipalId,
  authorizingPrincipalId?: PrincipalId, bemaxExecutorId?: PrincipalId,
  icvIdentityIds: PrincipalId[],
  repositories: {repositoryId: Identifier, ownerId: PrincipalId}[],
  tiers: Tier[], platforms: PlatformId[], targets: TargetId[],
  permittedActions: ActionId[], prohibitedActions: ActionId[],
  resourceLimits: {
    maxSpendUSD?: MonetaryLimit, compute?: ResourceLimit,
    buildCapacity?: ResourceLimit, storage?: ResourceLimit,
    externalServices?: ResourceLimit, credentials?: ResourceLimit,
    signing?: ResourceLimit, cloud?: ResourceLimit, production?: ResourceLimit
  },
  dependencyAuthorizationIds: Identifier[], evidenceReferences: EvidenceRef[],
  effectiveAt?: UTCInstant, expiresAt?: UTCInstant,
  revokedBy?: PrincipalId, revocationReason?: Text, revokedAt?: UTCInstant,
  priorVersionId?: Identifier, auditEventReferences: AuditRef[]
}
```

The symbolic types require definition in Kernel design; `ResourceLimit`
must capture units, scope and window. A decision and authorizing principal are
required when a decision is issued; `effectiveAt` is required for activation.
The original `jobId` maps to `manufacturingJobId`, `authorizedBy` maps to
the decision's `authorizingPrincipalId`, and original scope values require a
documented compatibility mapping. No conversion or storage is implemented.

<!-- /coderabbit-ai-generated:v1 -->

`factoryId` identifies the Factory; project/job and product owner are
required when applicable, including the AUTH-1 product context. Factory-wide
AUTH-0 must be representable without a fabricated project or job. The original
contract requires `projectId`; a future version or compatible companion is
needed before Factory-wide enforcement. Optional fields are not wildcard
grants: absent or ambiguous required context blocks affected actions.

Each repository is bound to verified ownership. Executor and ICV identity
permissions are explicit and never inferred from role names. Prohibited actions
and explicit denies take precedence. Each resource limit must include applicable
units, scope and time window as appropriate; absence is restrictive, not
unlimited. Dependency IDs must identify current prerequisite authorizations,
and evidence references must resolve to verifiable records without secrets.
The four Founder decisions remain pending. No limit, owner or waiver is chosen.

The [authorization lifecycle](authorization-architecture.md) defines the
proposed transition and enforcement model. The original `AuthorizationDecision`
enum remains an approval-decision vocabulary; lifecycle activation is separate.

## Recommended enforcement interfaces

<!-- /coderabbit-ai-generated:v1 -->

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
