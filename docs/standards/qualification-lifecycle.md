<!-- coderabbit-ai-generated:v1 -->

# Qualification execution lifecycle

**Status: DOCUMENTED_ONLY.** This is the authoritative definition of the
proposed Kernel requirement contract and execution states. Existing Python
types, APIs and schemas remain unchanged.

## Proposed Kernel contract

```typescript
interface QualificationRequirement {
  id: string;
  platform: string;
  profileVersion: string;
  severity: "blocking" | "warning";
  applicability: string;
  verificationMethod: string;
  requiredEvidence: string[];
  authoritativeSource: string;
  effectiveDate: string;
  lastVerifiedAt: string;
  status:
    | "identified"
    | "assigned"
    | "executed"
    | "evaluated"
    | "passed"
    | "failed"
    | "blocked";
}
```

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:94c0b9d2703b015c0838926043c8ae93c5c7de895a9773cbf8f1f31017ce4a8b -->

This proposed type is not implemented. It is insufficient by itself: add a
description; source URL and source version/publication date; applicability
exceptions; policy status distinct from execution status; provenance
verification status; expiry or next-review condition; owner; source snapshot
identifier; immutable evidence IDs and references; product/version/build,
platform/profile/release-candidate linkage; assignment and execution identity;
timestamps, reviewer, assessment attempt ID, reassessment reason, previous
attempt link and audit events. See [provenance](standards-provenance.md) and
[release evidence](release-evidence-integrity.md). In Revision 2 terminology,
`id` is the requirement identifier, `applicability` describes the
applicability conditions, and `lastVerifiedAt` records the last verification
date. Optional/unknown fields must be represented explicitly by the future
design; an empty string must not be accepted as proof of a date or
authoritative source.

<!-- /coderabbit-ai-generated:v1 -->

## States and permitted transitions

Each assessment attempt is scoped to one requirement revision and one release
context. BEMAX coordinates; an authorized policy owner registers source and
applicability; an authorized specialist executes; MAX-QA reviews evidence;
a gate consumes the resulting decision. Roles are conceptual and no actual
executor is implied.

| From → to | Responsible role | Required inputs and evidence |
| --- | --- | --- |
| new → `identified` | Policy owner / MAX-STANDARDS | Requirement ID, proposed profile, applicability and provenance record; unknown source is marked unverified. Registration alone is not a pass. |
| `identified` → `assigned` | BEMAX coordinator | Scoped release/requirement, authorized assignee with verified capability, verification method and expected evidence. Missing capability blocks. |
| `assigned` → `executed` | Authorized specialist | Recorded procedure, scope, time, tool/person and immutable raw result references, including errors. Execution alone is not a pass. |
| `executed` → `evaluated` | MAX-QA reviewer | Inspect provenance, applicability, current policy, evidence integrity, method, coverage and results; record an evaluation with evidence IDs. Insufficient evidence leads to blocked, not pass. |
| `evaluated` → `passed` | Authorized MAX-QA evaluator | Explicit accepted evidence demonstrates all applicable success criteria for the exact scoped requirement; record reviewer and evidence IDs. |
| `evaluated` → `failed` | Authorized MAX-QA evaluator | Evidence demonstrates a criterion is not satisfied; record reason, evidence and defects. |
| Any nonterminal state → `blocked` | Responsible coordinator or reviewer | Record the missing capability, evidence, source, authorization or other reason, affected scope and owner. Missing data is not failure evidence. |
| `blocked` → `identified` or `assigned` | Policy owner or BEMAX, respectively | Resolve the recorded blocker and revalidate scope, provenance, assignment and evidence; use a new attempt if relevant inputs changed. |

`passed` and `failed` are terminal for that attempt. No other transition
is permitted within an attempt. A new evaluation after failure, changed inputs,
new evidence or policy starts a linked new attempt at `identified`; the old
attempt remains immutable. A current `passed` result can become unusable
without mutating its historical record: an invalidation event marks the current
qualification blocked pending the new attempt. A `blocked` attempt cannot
pass without proceeding through assignment, execution and evaluation.

The policy lifecycle (draft, active, superseded, withdrawn, expired or unknown)
is separate from execution status. A requirement must never be passed merely
because it is documented, assigned or executed. An inapplicable requirement
is recorded with context, reviewer and rationale outside this execution-state
enum; unknown applicability is blocked, not assumed inapplicable.

## Reassessment

Changed or expired evidence, source, policy, build or qualification context
invalidates affected current results and gate decisions as defined in
[release evidence integrity](release-evidence-integrity.md). Record the reason,
time, actor, affected evidence and prior attempt; create a linked assessment.
Unaffected evidence may be considered only with explicit applicability review;
no previous pass is inherited automatically.
