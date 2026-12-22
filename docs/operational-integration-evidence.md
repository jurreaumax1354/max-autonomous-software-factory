<!-- coderabbit-ai-generated:v1 -->

# E2E-002 operational integration findings

**Status: PARTIAL.** Factory-side authorization binding and behavioral checks
are complete. Operational authorization, BEMAX and ICV integration are
**BLOCKED** in the connected workspace.

## Discovery and required inputs

Both accepted baseline commits are in the branch history. The connected
repository map exposes only the Factory repository. The current checkout,
staged inputs, connected knowledge, MCP resource listings and registered
services did not identify an approved operational connection. This finding
does not establish that the MAX capabilities are absent elsewhere.

| Capability | Existing Factory interface | Exact missing input |
| --- | --- | --- |
| Operational authorization | Legacy `PermissionBoundary`; new `AuthorizationProviderV1` host boundary | Owning system and repository/package, named trusted provider and approved local invocation, authenticated principal binding, grant and decision schemas, scope and resource limits, current expiry/revocation semantics, and attributable evidence references. |
| Synthetic grants | No operational grant issuer is connected | Approved local issuance and revocation procedure and a zero-spend, local-only grant for the preselected job, workspace, allowed actions and resource limits. No operational grant was issued. |
| BEMAX | `BEMAXController.assign(TaskAssignment)` protocol | Approved local entry point for objective submission, planning and assignment, dependency tracking, recovery and attributable run reports. Current coordinator does not invoke BEMAX. |
| ICV execution | `CapabilityRegistry` and `SpecializedRole` protocols | Approved local registry/execution adapters, authentic executor identity and scope binding, result and failure contract, and audit attribution. Current handler labels are local labels, not operational ICV identities. |

## Factory binding

The Factory-side request contains a protocol version, preselected synthetic job
ID, project, principal, executor, action and canonical workspace. Its normalized
response is an internal connector contract, not a proposed change to the
provider's API. Connect only a trusted adapter that authenticates the provider,
maps its real decisions and uses authoritative fresh revocation information.
No HTTP client, process invocation, credential loader or external action is
introduced. Provider mode and the legacy local permission path are mutually
exclusive; an unavailable or denying connector cannot select the legacy path.

Before a protected handler, the runtime checks binding to the exact request,
provider/evidence identity, active and unrevoked status, an effective UTC time
window and a local-only zero-spend scope, then persists the audit decision.
Denied stages block dependents; permitted independent tasks may continue.
The runtime creates only its local evidence directory before these checks.
Resource ceilings beyond the existing bounded local handlers, authentication
of real executors, the provider's underlying audit trail and revocation of
already-running work require the real integration. Local Gate A remains scoped
to the synthetic CLI and cannot grant authorization.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:d7e99d07ae1e6589e3c7d1b2d474b09abd042d17b2ddb42d9e83b0e1c5dae85e -->

## Validation status

Factory boundary tests use scripted normalized responses to verify allow,
denial with evidence, expiry, revocation, wrong request binding, nonlocal and
spending scope, missing evidence, provider outage and no fallback. The tests
also exercise the existing local graph and independent task continuation.
These are local behavioral results, not real provider decisions.

All requested tests involving the real provider, actual synthetic grant
lifecycle, BEMAX orchestration and operational ICV identity remain BLOCKED.
The existing synthetic runner remains available for the previous local
exercise; it was not substituted for missing operational integration.

## E2E-003 cross-repository discovery

**PARTIAL — provider source located; operational connections blocked.**
Read-only task references identified `jurreaumax1354/max-portal`. GitHub
metadata reported it public and active. Its `main` source was inspected at
`ce6db3fe13bb40dea03a7717b33733520214f553`. Source identity and call contracts below are verified at that
revision; running instances, credentials, and operational grants are unverified.

| Capability | Existing owner | Actual interface | Factory adapter | Verification |
| --- | --- | --- | --- | --- |
| Operational authorization | Portal-OS1 Worker, `max-portal` (verified related authority; complete MAX manufacturing grant owner remains unconfirmed) | [factoryGrant / factoryAuthorized / factoryFence](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/factory-authority.ts#L15): internal calls over D1. Governor product grants recorded in `security_audit`; issuance binds the original session; checks re-evaluate role, expiry and revocation. [project-to-Factory handoff](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/projects.ts#L175) creates Portal intake and invokes the Portal actor. | Existing `AuthorizationProviderV1` remains unbound. Portal's product-level boolean does not identify the Python job/executor/action/workspace or provide a normalized decision with a scoped grant. | Source verified; runtime BLOCKED. |
| BE-MAX | Portal-OS1 Worker, `max-portal` | [BE-MAX command handlers](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/bemax-commands.ts#L128): Governor-only POST `/api/bemax/commands/preview` and `/execute` under the commands prefix; bounded commands, proposal/confirmation for writes. The separate project handoff is restricted to an owned, completed MAX-GAMES project with required approval and starts the Portal actor. | No Factory objective adapter implemented. A Portal command or handoff is not proof that Python Factory jobs are supported. | Source verified; runtime BLOCKED. |
| ICV Mesh / ICVS | Portal-OS1 Worker, `max-portal` | [Governor registry](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/routes/icv-registry.ts#L45): `GET /api/registry/icvs` is Governor scoped. [private ICV gateway](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/project-icv-gateway.ts#L20): Worker-private `PROJECT_ICV_EXECUTOR` POST `/execute` with step idempotency, bound project/step/workflow/assignment/ICV, active identity, lease and reviewed inputs. | No adapter: private service binding and permitted executor scope must be established by owner. Registry rows alone do not establish execution. | Source verified; no live registrations or execution verified. |
| MAX-BRIDGE | Unconfirmed | [cross-node trust ADR](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/docs/architecture/MAX-SHARED-FOUNDATION-ADR.md#L38) requires an explicit trust boundary. Related bridge references do not identify an approved service under the MAX-BRIDGE name. | None; applicability to this connection needs owner confirmation. | BLOCKED. |
| Implementation / readiness control | Factory owns its local inventory; Portal owns its separate product actor | Factory `SCAFFOLDS`, dependency graph, and local readiness events in `src/factory/runtime/local.py`; upstream [ProductFactoryActor](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/factory.ts#L62) handles Portal product state. No shared authoritative readiness contract located. | Existing local path preserved; no external synchronization. | Local source verified; shared controller and readiness evidence BLOCKED. |

### Owner inputs required before connection

1. **Authorization:** Identify the authoritative scoped grant interface and
   version, or approve an existing trusted binding that supplies current
   job, authentic executor/principal, action, workspace, resource limits,
   expiry/revocation and evidence. Supply the nonproduction host and approved
   zero-spend, local-only grant issuance/revocation procedure. Do not interpret
   Portal's product grant, a Governor credential, or a development fixture as
   cross-repository authorization.
2. **BE-MAX:** The Portal owner must approve an isolated host, issuer/audience,
   staff identity path, and the action that hands off to this Factory, with job
   correlation and attributable status. Do not use the Portal MAX-GAMES handoff
   as a substitute for that action.
3. **ICVS:** Approve a private nonproduction service binding, synthetic scoped
   assignment, authentic registry identity, and inert local executor/provider
   under the [nonproduction host contract](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/docs/architecture/audits/MAX-COGNITIVE-RUNTIME-INTEGRATION-003-HOST-CONTRACT.md#L7). The gateway can route to inference; no approved
   local-only execution configuration was supplied.
4. **MAX-BRIDGE:** Identify its owning repository or service, versioned
   transport and peer identity, approved invocation, audit contract and
   isolated test procedure; confirm whether it is required.
5. **Implementation Control:** Confirm whether the Factory's local inventory is
   authoritative for this integration or provide the actual registry/readiness
   provider, versioned read interface and owner-authorized synthetic fixture.

### Verification limits

No adapter was added against an incompatible contract. No production or
nonproduction provider endpoint was called and no job, grant or credential
was created. Upstream contains [upstream handoff tests](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/tests/integration/project-factory-handoff.spec.ts#L42) and recovery/command tests; their
presence was verified in source, but those tests do not prove a live Factory
connection and were not run. Operational behavioral tests remain blocked.


<!-- /coderabbit-ai-generated:v1 -->
