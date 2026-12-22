<!-- coderabbit-ai-generated:v1 -->

# Governor / Manufacturing Authority — owner decision request

**REQUEST_PREPARED · not sent · no permission granted.** Packet ID: governor. Responsible: Governor and manufacturing authority owner.

Decide whether to approve the following interface for a later, separately authorized nonproduction trial: **GrantResolver.resolve → AuthorizationProviderV1.decide**. Limit: `one-job-decision-scope`, one named project, one job, one isolated environment. No production, spending, external distribution, grant issuance, binding activation or live execution through this request.

Implementation under review: jurreaumax1354/max-autonomous-software-factory at 6e0bf97bda13b8b5aca84c34a0b33ef1d147b78a and jurreaumax1354/max-portal at 7205d487557dbe105c9640faceef37fdbd2e88aa. Report any divergence before deciding. Related decisions: factory, portal, icvs.

## Required evidence

- **provider** — Confirm authoritative provider identity, existing binding, owner and authenticated invocation. Do not issue a grant.
- **translation** — Show lossless translation to job, project, repository revision, workspace, principal, executor, action, environment and resource limits. Portal product approval alone is insufficient.
- **issuance** — Identify authorized issuer, issuance procedure, validity window, renewal rules, expiry and current-status query.
- **withdrawal** — Identify revocation authority and audit references; show denied action and in-flight withdrawal handling.
- **delegation** — Document direct appointment or full permitted delegation chain including scope, dates, revocation and delegator decisions. Resolve delegation policy before relying on it.

## Return procedure

Return an explicit APPROVE or DENY in the [v1 record format](../owner-attestation-001.md), citing this packet, exact endpoint, task scope, exclusions and validity window. Provide separate identity, authority, original decision and current revocation evidence plus each item above as digest-addressed files. Include authenticated signer, appointment and any delegation chain for every required role. If a joint mandate is unavailable, withhold approval and explain the gap. Do not supply secrets or sign on behalf of another owner.

Use the owner-controlled evidence channel agreed with the independent custodian. The custodian must check the originals directly with their issuers and record a separate verification. The [unified register](../operational-connection-readiness-001.md) records decisions, not activation.
