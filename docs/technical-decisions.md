<!-- coderabbit-ai-generated:v1 -->

# Technical decisions and open questions

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ee0ad052de46673c66e1c109ef9924996d021b02657871d3dcd3957bc10811fa -->

The source-document prerequisite in the Founder-decision table is a
historical audit finding. MAX-FACTORY-DISC-CLOSE-002 classifies the five items
as governing references and directs closure of the reconciliation issue subject
to checks, while standalone-document status remains unverified. The four
reserved policy decisions remain pending. See the
[current reconciliation](governance/discovery-reconciliation-report.md).

## Decisions from Revision 2

<!-- /coderabbit-ai-generated:v1 -->

1. One Factory composes five tiers; MAX-STANDARDS is shared, MAX-QA evaluates,
   and gates enforce decisions. See [architecture](standards/max-standards-architecture.md).
2. Qualification profiles are versioned independently and bound to source,
   dates, applicability and evidence; freshness must be checked at decision time.
3. Technical and gameplay assessments are independent. Games need both for
   Gate A, including human playtesting when applicable. Automated tests cannot
   prove enjoyment, fairness or satisfaction.
4. One idea creates one new product repository and one initial manufacturing
   job. Updates remain in that product repository unless a separate
   architecture decision authorizes otherwise.
5. Gate A and Gate B are independent outcomes; submission and publication are
   distinct. This is a design directive, not implemented enforcement.
6. Conceptual types in the new documents are proposed internal design only;
   existing Python contracts and external APIs are unchanged.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:30aed01c685e08d464a43713795404d86154a12d41a93b952e83eff2aa85ff5e -->

## Revision 2.1 refinements

- [Standards provenance](standards/standards-provenance.md) requires a source,
  applicability, freshness and verification status for every requirement.
- [Qualification lifecycle](standards/qualification-lifecycle.md) is the
  authoritative proposed Kernel requirement interface and state transition
  design; policy status and execution status are distinct.
- [Human gameplay qualification](standards/human-gameplay-qualification.md)
  defines human evidence and audience/tier applicability.
- [Release evidence integrity](standards/release-evidence-integrity.md)
  defines four independent qualification records, exact gate evidence,
  release scope, invalidation and traceability. Prior passes are not inherited.

These are proposed design decisions; operational thresholds, identities,
retention and enforcement remain unimplemented and require approval.

## Founder or accountable-owner decisions needed

<!-- /coderabbit-ai-generated:v1 -->

| Question | Why it matters | Status |
| --- | --- | --- |
| Supply the named governing source documents and resolve conflicts | Revision 2 does not reproduce their full text. | BLOCKED |
| Assign policy owners, review cadence, expiry and stale-source handling | A snapshot must not silently remain current. | REQUIRES_FOUNDER_DECISION |
| Define applicability, thresholds, acceptable evidence and independent reviewers | Tiers and destinations differ; unsupported checks cannot pass. | REQUIRES_FOUNDER_DECISION |
| Define whether warnings, overrides or exceptions can ever be accepted, by whom and for how long | Blocking gaps must not be silently waived; external rules cannot be overridden by Factory policy. | REQUIRES_FOUNDER_DECISION |
| Define legal review and jurisdiction-specific obligations | Platform requirements and internal tests are not legal compliance. | REQUIRES_FOUNDER_DECISION |
| Choose versioning, storage, retention, evidence integrity and access model | Auditability and privacy depend on operational controls. | REQUIRES_FOUNDER_DECISION |
| Resolve existing Protocol/schema evolution and compatibility | Current Evidence, GateDecision and PlatformAdapter lack policy and provenance fields. | REQUIRES_FOUNDER_DECISION |
| Define lifecycle transitions, execution recovery, retry budgets and publication authority | No current state engine or authorized automatic distribution exists. | REQUIRES_FOUNDER_DECISION |
| Determine target platforms, device matrix, account eligibility and human test coverage | Profiles alone cannot establish real-world coverage. | REQUIRES_FOUNDER_DECISION |
| Resolve GitHub administration, branch protection, CI and ruleset access | Earlier inspection returned HTTP 403; no settings are changed here. | BLOCKED |

Until approved policy specifies otherwise, unknown or stale applicability and
missing blocking evidence prevent qualification. Escalate rather than silently
approve.
