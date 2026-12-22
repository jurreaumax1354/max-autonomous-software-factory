<!-- coderabbit-ai-generated:v1 -->

# Human gameplay qualification

**Status: DOCUMENTED_ONLY.** This is the authoritative definition of the
human-playtesting record and applicability design. MAX-QA's independent
technical and gameplay systems remain described in
[gameplay qualification](gameplay-qualification.md).

## Minimum human-playtesting record

Each record contains a unique test session ID; product identity and version,
build and release candidate; platform/device and applicable profile version;
scenario and objectives; method and conditions; participant information
appropriate to approved privacy and consent rules (use pseudonymous role,
relevant coverage and accessibility needs where possible, not unnecessary
identifying data); observations and outcomes; defect references and severity;
reviewer/evaluator; time; evidence location plus immutable evidence ID and
integrity reference; and evaluation status. Restricted participant information
must be stored separately with controlled access and approved retention.
Records and evidence are bound to the exact release context in
[release evidence integrity](release-evidence-integrity.md).

Keep these categories separately identifiable and independently reviewable:

1. Automated gameplay test results.
2. Human usability observations.
3. Gameplay balance assessments.
4. Accessibility observations.
5. Unresolved experience defects.

A session may reference multiple categories, but must not relabel automation as
human evidence or conflate observations, interpretations and defects.
Automated tests do not independently prove enjoyment, fairness, overall
usability or player satisfaction. Evaluators must preserve unresolved defects
and rationale rather than hiding them in a pass.

## Applicability by tier and audience

| Tier / audience | Human evaluation requirement |
| --- | --- |
| Micro, Standard, Advanced, Connected and Enterprise/Immersive games intended for human players | **Mandatory** before Gate A; record representative gameplay scenarios and relevant audience/device/accessibility coverage. Tier does not remove this requirement. |
| Non-game products with human interaction or immersive/simulation experience in any tier | **Conditional** on the approved profile, audience, accessibility and risk; record an accountable review of applicability. |
| Products without human interaction where an approved review finds gameplay/experience assessment inapplicable | **Recommended** where useful; document non-applicability and its reason. Other applicable technical/accessibility requirements still apply. |

Coverage, representative participation, minimum sample sizes, methods and
acceptance thresholds require founder-approved policy. Where mandatory or
determined applicable, missing human evidence blocks the gameplay assessment;
unknown applicability is blocked. An approved applicability decision is not
proof of satisfaction or platform acceptance. Tests involving people require
appropriate consent, privacy and safeguarding policies before execution.
