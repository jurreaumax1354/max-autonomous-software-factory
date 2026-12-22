<!-- coderabbit-ai-generated:v1 -->

# E2E-007: Founder decision on Implementation Control authority

**WS-D: decision brief ready; designation pending.** Accepted Factory
revision: `01a2e1680ef06e7754cd55cf3a9a1933a81e81b0`. This brief completes
the decision comparison in the [E2E-006 authority review](e2e-006-catalog-authority.md).
It does not appoint an owner, establish cross-system trust, or authorize
synchronization.

## Evidence and current ownership

- The [Factory runtime catalog](../src/factory/runtime/readiness.py) maintains
  first-party scaffold ID/version, tier, target, declared maturity,
  dependencies and explicit replacement metadata. `component_inventory()`
  and `tier_inventory()` are in-process views. `select_scaffold()` requires
  an explicit compatible version; it does not resolve replacement chains or
  promote maturity. Maintainer and maturity reviewer appointments remain
  unconfirmed.
- The [Factory job runner](../src/factory/runtime/local.py) emits
  `implementation-control.json`: observed time, requested scaffold, stage
  outcomes and dependencies, blockers, and local qualification tied to an
  audit digest. This is evidence about one execution, not a catalog write or
  proof of independent custody. The [Gate B evaluator](../src/factory/runtime/distribution.py)
  separately checks trusted destination evidence; an inventory entry cannot
  substitute for a verified release outcome.
- Portal source at `ce6db3fe13bb40dea03a7717b33733520214f553` exposes
  [Portal-OS1 Worker's ProductFactoryActor](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/factory.ts#L62)
  for its own product state, and the
  [ICVS Governor registry](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/icv-registry.ts#L45)
  for ICV identities and permissions. Neither inspected interface is a
  Factory scaffold catalog. The
  [Portal gap assessment](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/docs/architecture/implementation-gap-analysis.md#L226)
  is a checklist. A shared registry owner and interface remain unverified in
  the inspected Factory and Portal revisions.

## Options and recommendation

| Option | Authority and benefits | Consequence / evidence required |
| --- | --- | --- |
| A — designate the existing Factory catalog for its first-party local scaffold namespace | Factory maintainer owns versioned descriptors; an appointed reviewer controls maturity; Portal retains its product and identity inventories. Smallest change, one writer per namespace, immediate clarity about the existing local scope. | Founder records namespace, owning repository, maintainer, reviewer and effective revision. Catalog remains local until owners approve a versioned read contract; local maturity does not grant operational readiness or have precedence over a Portal grant. |
| B — designate an existing shared MAX registry | Named shared owner decides descriptors and maturity for a named namespace. Factory consumes its approved projection; downstream teams can use one shared record. | Founder identifies repository/service, accountable maintainer and reviewer, approved nonproduction read entry point, schema version, ownership map and a synthetic fixture. Until validated, Factory cannot enable shared reads, promote local maturity or infer that its records have been superseded. No added second writer or migration is implied. |
| C — defer designation | Existing Factory catalog continues as a local implementation inventory only. | No authority ambiguity is introduced into running jobs, but cross-repository synchronization and operational Implementation Control qualification stay blocked. |

**Recommendation: Option A for the first-party local scaffold namespace only.**
This recognizes the existing version-pinned implementation with minimal
scope. If an owner identifies a suitable shared registry with the evidence
listed in Option B, evaluate it before widening authority. If maintainership
or review authority cannot be named, retain Option C.

## Interoperability conditions before enabling shared reads

Use a read-only contract with explicit major version, publisher/tenant
identity, owning namespace, pinned source revision and freshness window.
Keep versioned declarations separate from timestamped observations. Pin each
qualified job to the exact scaffold version, manifest/archive digest and
attributable audit reference; require separate release-scope destination
evidence for Gate B. The existing local hash establishes integrity only
against a trusted reference; externally consumed evidence needs an approved
custodian, immutable reference and retention policy.

Agree which owner can revise, deprecate, or replace a version, and which
reviewer can promote maturity from evidence. Reject unknown versions,
duplicate conflicting records, stale or unavailable required evidence, and
unattested sources. Leave the current pinned job unchanged on refresh; a
replacement requires independent review and explicit reselection. No write
back, server polling or adapter development until the owner and approved
interface are selected. If a shared read is later mandatory, failure to
verify it blocks that path rather than falling back to a more permissive
record. The expressly local fixture path remains separate.

## Exact Founder response

Select **A, B or C**. For A or B, record: namespace and covered target scope;
repository/service and exact effective revision; named accountable maintainer,
maturity reviewer, and evidence custodian; and whether cross-system reads
remain disabled. To enable a shared read, also provide the registry owner's
approval, versioned read contract, authorized nonproduction caller and fixture,
freshness/retention policy and conflict precedence. For C, confirm the catalog
remains local and name the decision owner. This decision unblocks registry
authority and, only with the additional integration evidence, scoped read
qualification; it does not authorize manufacturing or distribution.
