<!-- coderabbit-ai-generated:v1 -->

# E2E-006: Implementation Control authority review

**WS-D: PARTIAL — Founder designation pending.** The accepted Factory baseline
is `b85d906e842d86bb2a18b657544612027c897069`. The existing catalog provides
bounded local scaffold selection and evidence. It has not been designated the
authoritative shared MAX registry.

## Existing ownership and interfaces

| Surface | Current responsibility | Interface and limits |
| --- | --- | --- |
| [Factory scaffold catalog](../src/factory/runtime/readiness.py) | Factory checkout maintains its first-party scaffold descriptors. | `SCAFFOLDS` is read-only in process. `select_scaffold` requires an explicit versioned key, compatible tier and target, and executable maturity. `component_inventory` and `tier_inventory` expose local views. Dependencies and replacement declarations are metadata; a replacement candidate is not automatically selected or qualified. |
| [Factory local job record](../src/factory/runtime/local.py) | The job runner records observed readiness. | `implementation-control.json` records job, time, requested scaffold, catalog, stage dependencies/outcomes, blockers and audit digest. `readiness_evidence` links the local completion result to the audit digest. Descriptors are not promoted by any job result. |
| [Portal ProductFactoryActor](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/factory.ts#L62) | Portal-OS1 Worker owns its Portal product actor and state. | No approved common scaffold catalog read interface connecting it to the Python Factory was identified. |
| [Portal ICV registry](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/icv-registry.ts#L45) | Portal-OS1 ICVS owns its scoped registry. | Governor-controlled ICV metadata does not determine Factory scaffold availability or maturity. |
| [Portal implementation gap assessment](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/docs/architecture/implementation-gap-analysis.md#L226) | Portal architecture reference. | An implementation checklist, not a verified shared runtime registry. |

The reviewed Factory and Portal revisions did not expose a verified shared
registry for this purpose. This finding is limited to the inspected sources;
the [provider prerequisite record](e2e-005-provider-prerequisites.md) and
[E2E-005 readiness register](e2e-005-readiness.md) remain the baseline evidence.

## Auditability and synchronization requirements

- Separate catalog declarations from observed results. A shared view must pin
  catalog owner, repository revision, schema version and scoped scaffold
  version; bind evidence to the same job, scope and artifact. Reject stale,
  mismatched, unsupported or ambiguous records rather than promoting maturity.
- Preserve provenance. Local audit hashes verify bytes against a trusted
  reference; local JSON is editable and is not independent custody, a signed
  decision, or representative operational evidence. A shared interface must
  specify accountable origin, immutable evidence references, review authority
  and retention.
- Pending designation, keep synchronization disabled. If a shared registry is
  designated, start with an owner-approved read-only versioned interface and a
  scoped synthetic fixture. Define freshness, conflict and unavailable-source
  handling before use. Do not overwrite catalog declarations from job reports,
  trigger implicit replacement, or write back across repositories without
  explicit authorization.
- Keep the registry, action authorization and completion gates separate.
  Availability in a catalog cannot issue a grant, approve publication or
  establish operational readiness.

## Founder decision required

Record either **(1)** designate the Factory catalog as the authority for an
explicit namespace and scope, naming its maintainer and maturity-review
authority, or **(2)** designate the existing shared registry, naming its
owner, authoritative namespace, versioned read interface, approved
nonproduction invocation and synthetic evidence fixture. If neither is ready
for designation, keep the Factory catalog local and shared synchronization
blocked. No designation has been supplied or inferred in this workstream.
