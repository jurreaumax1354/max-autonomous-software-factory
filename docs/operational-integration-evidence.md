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
