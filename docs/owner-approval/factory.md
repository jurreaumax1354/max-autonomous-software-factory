<!-- coderabbit-ai-generated:v1 -->

# Factory evidence custody — owner decision request

**REQUEST_PREPARED · not sent · no permission granted.** Packet ID: factory. Responsible: Factory service owner and evidence custodian.

Decide whether to approve the following interface for a later, separately authorized nonproduction trial: **FactoryInbox → LocalFactory.run → GateBSimVerifier.evaluate**. Limit: `evidence-custody-only`, one named project, one job, one isolated environment. No production, spending, external distribution, grant issuance, binding activation or live execution through this request.

Implementation under review: jurreaumax1354/max-autonomous-software-factory at 6e0bf97bda13b8b5aca84c34a0b33ef1d147b78a and jurreaumax1354/max-portal at 7205d487557dbe105c9640faceef37fdbd2e88aa. Report any divergence before deciding. Related decisions: beemax, icvs, portal, governor, sim.

## Required evidence

- **endpoint** — Identify endpoint owner, service identity, audience, authorized writers and restricted readers.
- **storage** — Name durable audit, artifact and receipt stores, isolation, immutability, backup and access audit.
- **acceptance** — Provide evidence acceptance and rejection criteria for decisions, identities, digests, event order and gate outcomes.
- **recovery** — Show restart reconciliation, replay prevention and recovery from a frozen snapshot; identify a separate recovery witness.
- **retention** — Specify independent verification responsibilities, retention period, legal holds where applicable, removal and deletion receipts.

## Return procedure

Return an explicit APPROVE or DENY in the [v1 record format](../owner-attestation-001.md), citing this packet, exact endpoint, task scope, exclusions and validity window. Provide separate identity, authority, original decision and current revocation evidence plus each item above as digest-addressed files. Include authenticated signer, appointment and any delegation chain for every required role. If a joint mandate is unavailable, withhold approval and explain the gap. Do not supply secrets or sign on behalf of another owner.

Use the owner-controlled evidence channel agreed with the independent custodian. The custodian must check the originals directly with their issuers and record a separate verification. The [unified register](../operational-connection-readiness-001.md) records decisions, not activation.
