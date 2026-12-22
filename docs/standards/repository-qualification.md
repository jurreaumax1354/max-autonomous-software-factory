<!-- coderabbit-ai-generated:v1 -->

# Product repository qualification

**Status: DOCUMENTED_ONLY.** This is Factory governance for each new product;
it is not an Apple or Google store requirement.

One idea → one new repository → one initial manufacturing job. Updates to an
existing product remain in that product's repository unless a separate approved
architecture decision authorizes another arrangement.

## Qualification record

Before manufacturing, create an auditable record bound to a point in time and
recheck it when ownership, access, source or policy changes. Include:

- Product identity, accountable owner, Factory Project ID and initial Job ID.
- Repository URL/ID, owner, access roles and evidence of permitted Factory access.
- Source-control protections, branch and review policies, and observed gaps.
- Dependency inventory and license and asset provenance.
- Build configuration, supported targets and test configuration.
- Security scanning configuration and actual scan status.
- Applicable platform qualification profile IDs, versions and effective dates.
- Release manifest and artifact linkage, or an explicitly pending manifest
  until artifacts exist; final verification is required at Gate A.
- Factory job linkage, reviewer, timestamp, evidence references, disposition
  and outstanding blocking items.

Qualification cannot be inferred from a repository URL or an empty template.
Unknown access, missing provenance or unavailable required configuration
blocks the affected manufacturing/release decision until reviewed. The Factory
must not create, transfer or configure repositories without explicit authority.
No repository qualification automation exists in the baseline.
