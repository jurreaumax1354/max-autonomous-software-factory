<!-- coderabbit-ai-generated:v1 -->

# Portal execution environment — owner decision request

**REQUEST_PREPARED · not sent · no permission granted.** Packet ID: portal. Responsible: Portal environment owner.

Decide whether to approve the following interface for a later, separately authorized nonproduction trial: **PROJECT_ICV_EXECUTOR / withEmbeddedProjectICV**. Limit: `one-isolated-workspace`, one named project, one job, one isolated environment. No production, spending, external distribution, grant issuance, binding activation or live execution through this request.

Implementation under review: jurreaumax1354/max-autonomous-software-factory at 6e0bf97bda13b8b5aca84c34a0b33ef1d147b78a and jurreaumax1354/max-portal at 7205d487557dbe105c9640faceef37fdbd2e88aa. Report any divergence before deciding. Related decisions: icvs, governor, factory.

## Required evidence

- **mode** — Select exactly one executor mode and identify its private binding owner and deployed revision. Configuration flags alone do not confer approval.
- **namespace** — Identify the isolated namespace, approved caller, authentication, private audience, filesystem and egress restrictions.
- **limits** — Specify CPU, storage, time and concurrency ceilings and zero spend. Supply enforcement evidence.
- **stop** — Name the emergency stop operator, signal, containment boundary and proof of worker termination.
- **recovery** — Specify teardown, restart reconciliation, access removal receipts, evidence location and custodian.

## Return procedure

Return an explicit APPROVE or DENY in the [v1 record format](../owner-attestation-001.md), citing this packet, exact endpoint, task scope, exclusions and validity window. Provide separate identity, authority, original decision and current revocation evidence plus each item above as digest-addressed files. Include authenticated signer, appointment and any delegation chain for every required role. If a joint mandate is unavailable, withhold approval and explain the gap. Do not supply secrets or sign on behalf of another owner.

Use the owner-controlled evidence channel agreed with the independent custodian. The custodian must check the originals directly with their issuers and record a separate verification. The [unified register](../operational-connection-readiness-001.md) records decisions, not activation.
