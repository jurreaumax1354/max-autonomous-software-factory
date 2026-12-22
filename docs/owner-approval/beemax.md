<!-- coderabbit-ai-generated:v1 -->

# BEEMAX / Portal — owner decision request

**REQUEST_PREPARED · not sent · no permission granted.** Packet ID: beemax. Responsible: BEEMAX operator and Portal transport owner.

Decide whether to approve the following interface for a later, separately authorized nonproduction trial: **PythonFactoryTransport.exchange → FactoryInbox.submit/read**. Limit: `submit-status-result`, one named project, one job, one isolated environment. No production, spending, external distribution, grant issuance, binding activation or live execution through this request.

Implementation under review: jurreaumax1354/max-autonomous-software-factory at 6e0bf97bda13b8b5aca84c34a0b33ef1d147b78a and jurreaumax1354/max-portal at 7205d487557dbe105c9640faceef37fdbd2e88aa. Report any divergence before deciding. Related decisions: portal, factory, governor.

## Required evidence

- **caller** — Identify the authenticated BEEMAX service caller and mapping to actorId. Show denial of another peer.
- **transport** — Identify the private nonproduction channel, its owner, endpoint, approved audience and mutual authentication. Prove neither peer can substitute a destination.
- **integrity** — Bind request fingerprint, operation, correlation and idempotency keys to replay controls. Show duplicate and changed-request outcomes.
- **results** — Name the durable result store and ACL. Supply restart, lost-acknowledgment reconciliation and restricted readback evidence.
- **withdrawal** — Name who can remove caller and transport access, how removal propagates, and how denial is logged.

## Return procedure

Return an explicit APPROVE or DENY in the [v1 record format](../owner-attestation-001.md), citing this packet, exact endpoint, task scope, exclusions and validity window. Provide separate identity, authority, original decision and current revocation evidence plus each item above as digest-addressed files. Include authenticated signer, appointment and any delegation chain for every required role. If a joint mandate is unavailable, withhold approval and explain the gap. Do not supply secrets or sign on behalf of another owner.

Use the owner-controlled evidence channel agreed with the independent custodian. The custodian must check the originals directly with their issuers and record a separate verification. The [unified register](../operational-connection-readiness-001.md) records decisions, not activation.
