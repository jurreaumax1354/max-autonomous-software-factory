<!-- coderabbit-ai-generated:v1 -->

# MAX-SIM / Portal — owner decision request

**REQUEST_PREPARED · not sent · no permission granted.** Packet ID: sim. Responsible: MAX-SIM service and Portal environment owners.

Decide whether to approve the following interface for a later, separately authorized nonproduction trial: **SimBinding → SimAuthority.authorize → SimReceiptTrust.authentic**. Limit: `simulated-lifecycle-only`, one named project, one job, one isolated environment. No production, spending, external distribution, grant issuance, binding activation or live execution through this request.

Implementation under review: jurreaumax1354/max-autonomous-software-factory at 6e0bf97bda13b8b5aca84c34a0b33ef1d147b78a and jurreaumax1354/max-portal at 7205d487557dbe105c9640faceef37fdbd2e88aa. Report any divergence before deciding. Related decisions: governor, factory, portal.

## Required evidence

- **destination** — Identify the approved nonproduction destination, Factory audience, profile and simulation-only completion conditions. Exclude real publication.
- **issuer** — Identify trusted issuer and independent verification-key registration, fingerprint, provenance and validity. Exclude fixture keys.
- **custody** — Name destination signing custodian and rotation and cutover procedure. Provide no private key material.
- **withdrawal** — Show revocation, issuer deauthorization, historical evidence quarantine and denial under stale trust.
- **receipt** — Define authenticated receipt return, challenge consumption, replay storage, signed byte retention and independent verification against artifact and manifest.

## Return procedure

Return an explicit APPROVE or DENY in the [v1 record format](../owner-attestation-001.md), citing this packet, exact endpoint, task scope, exclusions and validity window. Provide separate identity, authority, original decision and current revocation evidence plus each item above as digest-addressed files. Include authenticated signer, appointment and any delegation chain for every required role. If a joint mandate is unavailable, withhold approval and explain the gap. Do not supply secrets or sign on behalf of another owner.

Use the owner-controlled evidence channel agreed with the independent custodian. The custodian must check the originals directly with their issuers and record a separate verification. The [unified register](../operational-connection-readiness-001.md) records decisions, not activation.
