<!-- coderabbit-ai-generated:v1 -->

# Operational Integration 001 — Gate B

**Local verifier: IMPLEMENTED. Operational verification: APPROVAL_PENDING.**
The Founder approved the track. No destination selection, owner approval,
destination trust binding, authenticated history or distribution authorization
for this exercise was supplied.

## Candidate and selection record

| Option | Source evidence | Qualification |
| --- | --- | --- |
| MAX Marketplace review | Portal and Marketplace Workers. [Seller intake](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/marketplace-seller.ts#L36) records a digest of the decoded bytes and an idempotency key. Inputs include title, summary, category, price, file name, bytes and rights confirmation. [Owner upload and review](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/marketplace-seller.ts#L90) require Governor identity; review records the actor, decision and time. | Source-backed candidate for acceptance review only. No approved sandbox, account, owner or trusted event export. Operational Marketplace/Portal owners and applicable Governor must attest the actual environment. |
| MAX Marketplace publication | [Listing revisions](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/marketplace-publications.ts#L38) expose source digest, submission ID and publication fields. [Publication is separate](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/marketplace-publications.ts#L70), requires explicit confirmation, and derives a PNG listing preview from approved source. | The inspected publication path does not demonstrate delivery or availability of a Factory Python archive. No publication scope approved. |
| Local synthetic history | [Test-only histories](../tests/test_destination_verification.py) and existing synthetic outputs. | Local verification only. It is not a destination, trusted issuer or evidence of a destination's decisions. |

**Selection: none.** No second approved nonproduction interface was found in
the supplied sources. A recommended next decision is whether to scope an
owner-approved Marketplace trial to **acceptance** of a selected compatible
artifact, or to name a different destination with the required package and
evidence interfaces. This report selects neither.

## Local evidence boundary

[The verifier](../src/factory/runtime/destination_verification.py) reads the
exact package bytes and compares SHA-256 with the release scope before
reading observations. The scope contains job, product, release candidate,
build, destination, platform, profile version and package digest. The
owner-approved source must bind the expected manifest and attest the
package validation, account eligibility, declarations, current authority and
authentic complete event history. The verifier pins the normalized issuer,
owner-approved policy reference, profile and freshness window. No trust key
or mechanism was supplied by an actual destination. Pinned text fields are
consistency checks, not authentication.

Validation, submission, processing, acceptance, rejection and publication
are distinct observations; only an explicit approved terminal condition
can satisfy [the existing evaluator](../src/factory/runtime/distribution.py).
An identical event ID and payload are processed once per history. Conflicting
IDs, unordered or conflicting histories, mismatched submission IDs and stale
observations are rejected. This interface expects a complete, authenticated
history per read; it does not persist a remote event log or perform
cross-request replay detection. The owner-approved source must verify
currentness and completeness, including withdrawals or policy changes, or
return no history. There is no fallback or external invocation in this
change.

## Exact approval return

The **Founder** selects the destination, package/profile and completion
condition. The **destination and environment owners** supply their approval
references, isolated endpoint or approved receipt export, pinned issuer,
trust method, test account reference, evidence retention, revocation and an
authorized compatible synthetic receipt tied to the exact manifest digest,
submission ID and distinct outcome IDs. The **authorized AUTH-4 issuer**
supplies the scoped grant for any actual distribution action, with actor,
audience, package/action, validity and revocation. Prefer a read-only history
from an already authorized trial. Do not send credentials. See the earlier
[Gate B approval packet](e2e-007-gate-b-approval.md) for the owner checklist.

Local tests checked exact package and candidate identity, untrusted or missing
evidence, stale and conflicting outcomes, duplicate handling, a rejected
outcome, submission without acceptance, and acceptance without publication.
No sandbox, contact, submission, destination authentication or live outcome
was verified.
