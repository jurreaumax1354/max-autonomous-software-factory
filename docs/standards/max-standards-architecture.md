<!-- coderabbit-ai-generated:v1 -->

# MAX-STANDARDS architecture

**Status: DOCUMENTED_ONLY.** This is a shared Factory capability across all
five tiers. It is not a sixth tier, separate Factory, replacement for MAX-QA,
or authority to declare legal or regulatory compliance. No registry, monitor,
executor, QA engine or gate in this document is operational.

## Responsibilities and dependency direction

1. BEMAX selects product, destination and account context and coordinates work.
2. MAX-STANDARDS resolves independently versioned platform profiles and maps
   product attributes to applicable requirements and verification requests.
3. BEMAX assigns checks only to specialist ICVs whose capabilities and
   authorization have been verified. Missing or revoked capability is a
   blocked check, not a pass.
4. Specialists generate candidate results and evidence. MAX-QA evaluates
   technical and applicable gameplay quality independently and submits
   evaluated evidence to an Evidence Register.
5. The Evidence Register provides immutable, provenance-bearing snapshots to
   MAX-QA and gates. MAX-QA evaluates the snapshot and creates a qualification
   report; gates consume the report and snapshot to enforce Gate A/B criteria.

The intended order is BEMAX → MAX-STANDARDS → profiles → specialist
assignments → MAX-QA → Evidence Register → gates. To avoid a dependency cycle,
the register is a lower-level storage service with no dependency on MAX-QA or
gates: candidate evidence is registered before final QA evaluation, and the
evaluation itself is recorded as a new immutable entry. Gates read a fixed
snapshot; they do not call back to cause QA or policy reevaluation. BEMAX
initiates a new evaluation when a later snapshot or policy requires it.

## Conceptual typed model

The following is a design vocabulary, not executable code, a new external API,
or a claim that existing Python types already implement it.

```text
enum Severity = BLOCKING | WARNING
enum PolicyStatus = DRAFT | ACTIVE | SUPERSEDED | WITHDRAWN | EXPIRED | UNKNOWN
PlatformQualificationProfile = {
  platform: PlatformIdentifier,
  profileVersion: Version,
  effectiveDate: Date,
  sourceReferences: NonEmptyList<SourceReference>,
  requirements: List<Requirement>,
  policyStatus: PolicyStatus,
  expiresAt: Optional<DateTime>,
  lastVerifiedAt: Optional<DateTime>,
  nextReviewAt: Optional<DateTime>
}
Requirement = {
  requirementId: StableIdentifier,
  description: Text,
  severity: Severity,
  applicabilityConditions: PredicateSpecification,
  verificationMethod: MethodSpecification,
  requiredEvidence: List<EvidenceSpecification>,
  authoritativeSource: SourceReference,
  sourceVersionOrPublicationDate: VersionOrDateOrUnknown,
  effectiveDate: DateOrUnknown,
  lastVerificationDate: DateOrUnknown,
  policyStatus: PolicyStatus,
  expiresAt: Optional<DateTime>,
  nextReviewAt: Optional<DateTime>
}
SourceReference = { url: HTTPS_URL, sourceVersionOrPublicationDate: VersionOrDateOrUnknown,
  effectiveDate: DateOrUnknown, retrievedAt: DateTime, snapshotDigest: DigestOrUnknown }
```

Each requirement must carry its own source and verification information, even
when it inherits a source from the enclosing profile. Identifiers and versions
are stable and unique in their scope; revisions create immutable snapshots.
Unknown dates and versions must be recorded as unknown, not invented. Evidence
records should bind requirement ID and profile version, product/job/build,
platform and destination, producer, authorized method, time, artifact reference
and integrity digest, outcome, reviewer and source snapshot. Access and
retention must respect the future approved policy.

## Lifecycle, change detection and blocking

A responsible policy owner proposes a draft, records sources and applicability,
reviews and activates a version with an effective date, then supersedes or
withdraws it as appropriate. A scheduled monitor compares authoritative sources,
records retrieved time, version/date and change evidence, and creates a review
task; a detected change does not automatically approve a new policy. Monitor
cadence and reviewer authority require founder decision.

At evaluation time, check activation, effective date, expiry, next review,
source freshness and product context. A missing verification date or review
deadline, missed deadline, source change, inaccessible source, unknown effective
date/status, or expired/superseded/withdrawn snapshot makes the affected
requirement stale or unresolved pending review; historical evidence remains
auditable but does not prove current qualification. Unknown applicability,
missing capability, missing or mismatched evidence and failure of a blocking
requirement block the affected gate. Warnings remain visible in the report;
handling and any exception authority require an explicit approved policy.
Internal overrides cannot create external approval or waive platform policy.

Reports identify each applicable, not-applicable (with rationale), blocked,
failed and passed requirement; its source/version, freshness, evidence and
decision are linked to the product, build, destination and evaluation time.
See [platform matrix](platform-qualification-matrix.md),
[quality](gameplay-qualification.md) and [gates](gate-qualification-requirements.md).
