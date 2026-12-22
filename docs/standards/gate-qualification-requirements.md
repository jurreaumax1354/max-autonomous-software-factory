<!-- coderabbit-ai-generated:v1 -->

# Gate qualification requirements

**Status: DOCUMENTED_ONLY.** Existing `Gate`, `GateDecision` and
`GateEvaluator` are records/protocols only and do not enforce these criteria.
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:11300c37e501d66ae7a58e3a4a3e1ac50555545181bc7205817d42201d00fe38 -->

A gate evaluates a fixed product/build/destination, profile version and
provenance-bearing evidence snapshot. Missing, stale, unknown or failed
blocking requirements prevent approval; warnings and exception handling require
approved policy. See [MAX-STANDARDS](max-standards-architecture.md).

Each decision must reference the exact immutable IDs and versions of its
supporting product, gameplay, platform and distribution records as applicable,
bound to product version, build, platform, profile and release candidate.
[Release evidence integrity](release-evidence-integrity.md) defines record
scope, reuse, invalidation and lineage. A prior release's pass is not inherited.
[Qualification lifecycle](qualification-lifecycle.md) defines how affected
requirements are reassessed before a gate can be approved again.

<!-- /coderabbit-ai-generated:v1 -->

## Gate A: Product Complete

Evidence must cover functional product requirements; complete source and
assets; independent technical qualification and applicable gameplay
qualification; applicable platform builds and compatibility; security and
privacy; accessibility; performance; documentation; verified delivery
manifest; and current standards qualification. A game requires both quality
systems and applicable human playtesting. Approved non-applicability must
record the reason and reviewer. The delivery manifest must be bound to the
verified artifacts and evidence; current data classes do not perform this
verification.

## Gate B: Distribution Complete

For each destination, require validated destination-specific packages,
publishing account eligibility, required declarations, explicit distribution
authorization, authorized submission, actual destination responses,
destination-specific completion conditions and verified distribution evidence.
Gate B is evaluated independently per destination and does not follow
automatically from Gate A or upload.

Where applicable, record **packaged**, **validated**, **submitted**,
**processing**, **accepted**, **rejected** and **published** as distinct
states with timestamps, destination and actual evidence. Providers may omit or
use different states; mappings and completion criteria need destination-specific
approval. Rejection or unresolved processing is not publication. An upload or
internal test is not proof of external acceptance or certification.
