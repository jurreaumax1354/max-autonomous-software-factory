<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:2a779ce4c29a65bf7356ee7a3916978668d3d664ada9432be3173b35059c3123 -->

# MAX-FACTORY-FIVE-TIER-PRODUCTION-001 — execution report

**Overall: PARTIAL.** Five tier implementations passed their local synthetic
scope. Operational MAX integration, production platform and experience
qualification, and Gate B remain blocked where applicable.

On 2026-12-22, the local evidence runner completed five tier jobs in a
concurrent wave alongside a controlled denied job. Each of the five success
jobs was rebuilt in an independent workspace and all manifest delivery
entries had identical hashes. A separate run of the original Micro repair
control detected a failed acceptance case, repaired once and passed the
retest. The concurrently denied Connected job produced no executable or
Gate A result; independent inventory and the other jobs completed.

| Tier | Primary job ID | Artifact | Gate A local | Gate B |
| --- | --- | --- | --- | --- |
| T1 | `synthetic-446057753d6344f791b86b65f1835c5f` | `queue-planner.pyz` | Pass | Blocked |
| T2 | `synthetic-082c4a5ba422452489010dc2d248872e` | `progress-quest.pyz` | Pass | Blocked |
| T3 | `synthetic-b4ceff8d67794dcc9460748880f6ac16` | `scene.pyz` | Pass | Blocked |
| T4 | `synthetic-e3a6d343ece34aa2b0092e0e639539bf` | `session-sync.pyz` | Pass | Blocked |
| T5 | `synthetic-d868a8942d164559a53d43ceed6752d3` | `immersive-replay.pyz` | Pass | Blocked |

The generated evidence bundle contains `qualification.json`, exact job
reports, local catalog records, command and authorization evidence, and the
packaged source, asset, manifest and executable for each passing job. The
runner verifies artifact and manifest hashes against the Gate A event and
checks authorization immediately preceding task assignment. SHA-256
references detect byte differences against the recorded value; they are not
a substitute for signed external evidence or a trusted registry.

Validation uses the [cross-tier integration check](../tests/test_five_tier_production.py).
Reproduction instructions are in the [qualification matrix](five-tier-production-001-qualification.md).
See the [inspection](five-tier-production-001-inspection.md), [implementation](five-tier-production-001-implementation.md)
and [dependency register](five-tier-production-001-dependency-register.md)
for scope and owner handoff. No external integration, production operation,
merge, push, publication or deployment was performed.


<!-- /coderabbit-ai-generated:v1 -->
