<!-- coderabbit-ai-generated:v1 -->

# Founder decision register

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:d96acc1419347173b9b2997727f54261252ba7958981d36f3bce03a9d3f6235c -->

This is an evidence inventory, not an authorization or a policy decision.
Under MAX-FACTORY-DISC-CLOSE-002 the following four decisions remain explicitly
**PENDING**: MAX-STANDARDS ownership, standards review intervals, qualification
thresholds, and exception and waiver authority. The Kernel may provide
configuration interfaces for later decisions; it must not silently select
policy values or authority.

The Founder-issued Revision 2 and 2.1 requests contain directives; the
repository also contains designs produced in response. No independent
acceptance record for the proposed designs or the four specific decisions
below was found in the available committed history.

<!-- /coderabbit-ai-generated:v1 -->

| Decision | Existing documented position and evidence | Approval status | Decision remaining |
| --- | --- | --- | --- |
| MAX-STANDARDS ownership | [MAX-STANDARDS architecture](../standards/max-standards-architecture.md) describes a responsible policy owner; [technical decisions](../technical-decisions.md) says to assign policy owners. No named owner or delegate is recorded. | Role is a proposed design; named appointment not found. | Founder identify the accountable owner, delegation, reviewer and authority boundaries. |
| Standards review intervals | [Standards provenance](../standards/standards-provenance.md) proposes expiry or next-review conditions and reassessment; [technical decisions](../technical-decisions.md) leaves cadence open. | Freshness controls are documented design; no interval approved in the inspected repository. | Founder choose review cadence or conditions, ownership and treatment of missed reviews. |
| Qualification thresholds | [Platform matrix](../standards/platform-qualification-matrix.md) lists tier areas; [human gameplay](../standards/human-gameplay-qualification.md) says thresholds and sample sizes require approved policy; [technical decisions](../technical-decisions.md) leaves thresholds and evidence open. | Categories and requirement for evidence are recorded; numeric thresholds and acceptance authority not found. | Founder approve applicable thresholds, evidence quality, coverage, and accountable evaluators by product/platform. |
| Exception and waiver authority | [Technical decisions](../technical-decisions.md) leaves warning, override and exception approval open; [MAX-STANDARDS architecture](../standards/max-standards-architecture.md) says internal overrides cannot waive platform policy. | Proposed safety boundary and unresolved decision; no specific waiver authority or process established. | Founder decide whether internal exceptions are allowed, approval roles, scope, evidence, expiry and audit; external platform decisions remain with the platform. |

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:5362c39ae3e8458492539f717c258f7d2665c528dfe3099b7f7f33f29982ec94 -->

Revision 2 explicitly requires a missing blocking requirement to prevent Gate A;
that directive is not evidence of a numerical threshold or an authorized waiver.
The documented interim approach to unresolved or stale evidence is a design
position, not proof of operational enforcement or Founder acceptance of every
detail. See [source register](governing-source-register.md) for limits and
[reconciliation report](discovery-reconciliation-report.md) for next steps.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:5ee158f2a9d215c435ebd84cbcfffcd53b7d995f69a92173266be8d9e567e113 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ef4135c4e8f8755ca69d82412f6b10324f7a614cab170e02b0848fda63c8d866 -->

The [authorization design](../architecture/authorization-architecture.md)
does not resolve the four pending standards decisions or grant authorization.
The lifecycle and companion contract remain design proposals. In addition,
the following decisions are **PENDING**:

- **Approver delegation:** The Founder must decide who may approve each gate,
  whether authority can be delegated, and the permitted scope.
- **Revoker delegation:** The Founder must decide who may revoke each grant
  and whether revocation authority can be delegated.
- **Delegation validity and revocation rules:** The Founder must decide when
  a delegation becomes valid, when it expires, and who can revoke it and how
  that affects dependent grants.

Authorization without expiry, resource windows and ceilings, evidence and
retention, and versioning of the Factory-wide context remain open design
questions. No values or authorities are selected here.

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->
