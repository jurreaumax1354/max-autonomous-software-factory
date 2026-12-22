<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f8571882713651c4ef62e1bf2927513329c0e0276c363ff9abe6054a76d0ee20 -->

# Manufacturing authorization policy

**Status: DOCUMENTED_ONLY.** This integrates the Founder-supplied definitions
in MAX-FACTORY-AUTH-INTEGRATION-001, citing MAX-FACTORY-AUTH-001 v1.0.
A separate full directive was not found in the inspected repository or supplied
in this request; the transition and enforcement details identified below as
proposals require reconciliation with it. This document grants no authorization
and no control described here is implemented.

## Five authorization gates

These gates apply to **all five tiers**: Micro, Standard, Advanced, Connected,
and Enterprise/Immersive. They are separate from Gate A (Product Complete) and
Gate B (Distribution Complete). A completion decision is not an authorization
decision; authorization is not proof of completion or external acceptance.

| Gate | Founder-supplied responsibility and required basis |
| --- | --- |
| AUTH-0 | Verify operational Factory readiness using demonstrated operational capabilities and evidence, not registered capabilities alone. |
| AUTH-1 | Authorize a specific product and manufacturing scope: identified product, owner, tier, platforms, scope, repository ownership, budget, autonomy mode and acceptance criteria. |
| AUTH-2 | Enable scoped autonomous BEMAX/ICV execution. Ordinary implementation decisions within approved scope need no repeated Founder approval. |
| AUTH-3 | Authorize specified external resources, credentials and financial commitments. It is not inferred from manufacturing authorization. |
| AUTH-4 | Authorize specified distribution, deployment or publication actions. It is not inferred from manufacturing authorization or Gate A. |

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:227e8d3d58d829c825892ed62437218308ba1fc7dc428d45b58933e87ea2685d -->

Manufacturing requires demonstrated AUTH-0 readiness and valid, applicable
AUTH-1 and AUTH-2 decisions. An approved decision must also be activated after
the applicable checks before it grants executable permission. For an action
involving external resources, credentials or financial commitments, AUTH-3 is
additionally required as applicable. A distribution, deployment or publication
action needs AUTH-4 for that exact action and target, and AUTH-3 too when it
uses a protected resource or makes a financial commitment. Other applicable
checks and completion criteria still apply; neither grant infers the other
gate's grant.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:6435040f862b4d7f9269c62e9a4a53c9c165766450da1220d2c716bab9a53f33 -->

## AUTH-0 readiness evidence

The decision maker reviews current evidence that capabilities needed for the
intended work actually operate, including authorized execution and traceable
outcomes, not just registry entries. Bounded demonstrations can use explicitly
authorized synthetic fixtures: for example, exercise identity and assignment,
a permitted build or test, isolation and audit recording. These are examples,
not a claim that any demonstration has occurred or a fixed threshold. Missing
evidence for a required capability blocks readiness pending review; the
applicable evidence criteria and authorities must be established without
silently deciding reserved policy. Readiness demonstrations do not authorize
manufacturing a product.

## Autonomous work and stop conditions

<!-- /coderabbit-ai-generated:v1 -->

With valid AUTH-1 and AUTH-2, and AUTH-0 readiness, qualified executors may
within the approved scope generate requirements and plans, select compatible
approved engines, create source and original assets, execute approved builds,
run tests and bounded repairs, generate documentation and assemble delivery
packages. Ordinary in-scope choices do not require routine renewed Founder
approval. Protected operations still require their applicable authorization
checks and traceable records before execution.

Stop or isolate affected work when a required authorization is missing,
revoked or expired, a critical security failure occurs, a resource limit is
exceeded, or a protected action lacks permission. Independent tasks whose
own applicable authorization, readiness and limits remain valid may continue.
A stop is not a grant to repair, spend or publish beyond scope.

## Restrictive resource defaults

Manufacturing permission does not imply spending permission. No paid service
activation without applicable AUTH-3; no credential access without scoped
permission; no external schema or database changes without explicit
authorization covering the resource and action under AUTH-3; no production
deployment without applicable AUTH-4 and any applicable AUTH-3; and no ICV
self-expansion of permissions. A `maxSpendUSD: 0` example is a
restrictive default for an ungranted spend scope, not a universal approved
budget or a grant to spend. The authoritative approved budget is specific to
the product and resource authorization.

## Portal Runner status

Portal Runner is the first scheduled product, with job
`MAX-FACTORY-T1-JOB-001`. The following are Founder-supplied status
statements, not authorization records or evidence that any gate has passed.
Manufacturing must not begin until applicable readiness and authorization
conditions pass.


<!-- /coderabbit-ai-generated:v1 -->

| Control | Current status |
| --- | --- |
| AUTH-0 | NOT VERIFIED |
| AUTH-1 | NOT GRANTED |
| AUTH-2 | NOT ACTIVATED |
| AUTH-3 | NOT ESTABLISHED |
| Gate A | NOT EVALUATED |
| AUTH-4 | NOT GRANTED |
| Gate B | NOT EVALUATED |

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:715874a5042528fbf97b1fbb612b4fcef5cf7325d15fec6476e36922a3f8ace1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:d0a5ba0279cedde09120cb6bfd623d971f663a388764dd05dfddd80275396fdf -->

The proposed [authorization lifecycle and resource boundaries](../architecture/authorization-architecture.md)
distinguish approval from activation and specify Factory-wide context, expiry,
revocation and isolation. The [Kernel contract](../architecture/kernel-contracts.md)
keeps the original decision interface while documenting a proposed companion
context. Neither document activates a gate or decides reserved Founder policies.

<!-- /coderabbit-ai-generated:v1 -->


<!-- /coderabbit-ai-generated:v1 -->
