<!-- coderabbit-ai-generated:v1 -->

# Standards provenance

**Status: DOCUMENTED_ONLY.** This is the authoritative provenance definition for
Revision 2.1. No registry, source monitor or policy validation exists yet.
A requirement is not current platform policy merely because it appears in a
document or an internal profile.

## Minimum provenance for each requirement

Bind each immutable requirement revision to:

- Stable requirement identifier, platform and profile version.
- Authoritative source identity and URL; the source snapshot reference and
  integrity identifier; policy/documentation version or publication date
  when available.
- Effective date, last verification date, applicability conditions and
  explicitly documented exceptions, with the context and rationale for each.
- Expiration date or a next-review condition, responsible policy owner and
  review deadline or condition; required evidence specifications and actual
  immutable evidence references once collected.
- Current verification status from the
  [qualification lifecycle](qualification-lifecycle.md), as well as separate
  policy status and provenance-verification status.

A source that cannot be established as authoritative is marked
`unverified_provenance`; missing, unverifiable or inaccessible source details
are recorded as unknown, not invented. Never label such a requirement current
platform policy. An unknown effective date, last verification date, review
condition, version when necessary for interpretation, or applicability blocks
the affected blocking qualification until reviewed. Retain the fact that a
source did not publish a version/date, and record retrieval time separately;
retrieval does not prove an effective date. Requirement records may also
represent MAX internal rules, but their internal origin must be labeled and
not attributed to an external platform.

## Source changes and expiry

A future monitor detects source changes or failed checks and opens a policy
review with the old and new source snapshot IDs, detection time and impacted
requirement/profile versions. Until an authorized policy owner validates the
change and affected applicability, the impacted requirement is unresolved.
Expiration, a missed review condition, inaccessible sources, supersession,
withdrawal or unknown freshness likewise triggers reassessment. Persist
historical decisions as historical; invalidate affected current qualification
and open a new assessment under the
[lifecycle](qualification-lifecycle.md). Never silently update an active
requirement or overwrite a historical snapshot. Monitoring schedule and
approval authority require founder decision.

The [platform matrix](platform-qualification-matrix.md) records source
observations at a particular date, not active requirement records.
