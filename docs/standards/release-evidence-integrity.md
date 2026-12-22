<!-- coderabbit-ai-generated:v1 -->

# Independent release qualification and evidence integrity

**Status: DOCUMENTED_ONLY.** This is the authoritative design for release
evidence identity, applicability, invalidation and lineage. The four
qualification records are separate even if they reference shared evidence:

| Record | Meaning and minimum evidence |
| --- | --- |
| Product qualification | Functional requirements, source/assets, technical quality, documentation and verified delivery manifest for the scoped build. |
| Gameplay qualification | Separate gameplay evaluation, human evidence where applicable, automated results and unresolved defects. |
| Platform qualification | Applicable current profile/requirement assessments and evidence for the specific platform and destination. |
| Distribution qualification | Destination package validation, account eligibility, declarations, authorization, submission and actual destination responses. |

Each immutable evidence record has an opaque unique evidence ID, type, an
immutable content/version reference, integrity digest with algorithm and
verification result, producer and method, creation time, reviewer, outcome,
and access/retention classification. A reference identifies a specific
immutable object version, not merely a mutable path or URL. A future evidence
register must verify integrity and prevent replacement or deletion inconsistent
with approved retention policy; neither the identifier nor a digest alone
provides immutability, authorization or authenticity.

Each qualification record and each Gate A/Gate B decision binds the exact
evidence IDs and versions, requirement and profile versions, product and
product version, source revision, dependencies/assets and build configuration,
build ID, platform/destination, release candidate, evaluator, decision time,
and result. Where a profile is not applicable, record an explicit reviewed
reason. Gate A consumes the appropriate product, applicable gameplay and
platform records. Gate B independently consumes distribution evidence for each
destination as well as the exact relevant product/platform context. A Gate A
pass or upload alone cannot establish Gate B.

## Applicability, invalidation and lineage

An earlier release's pass is never automatically inherited by a new release.
Before considering reuse of an immutable evidence item, an authorized evaluator
must explicitly compare its scope and current applicability, freshness,
integrity, source provenance and relevant inputs against the new release,
record the rationale, and issue a new scoped assessment/decision. If the
comparison is unknown, fails or policy requires new evidence, the affected
requirement is blocked pending reassessment. Reuse of evidence never reuses a
decision by implication.

Changes to source, dependencies, assets, build configuration, platform
policies, evidence or other qualification-relevant inputs trigger impact
analysis and reassessment of affected requirements, records and gate decisions.
Expired evidence, changed applicability, revoked authorization, missing or
unverifiable references, and altered source snapshots have the same effect.
Reassess before the affected gate may be approved again; do not imply that
unaffected requirements automatically pass. Record immutable invalidation and
supersession events linking old and new product versions, release candidates,
assessments, policy snapshots and decisions. Preserve historical evidence and
decisions with their status at the time; current validity is a separate
derived view. Review roles, evidence retention, methods of verifying
immutability and the exact impact rules require founder-approved policy.
