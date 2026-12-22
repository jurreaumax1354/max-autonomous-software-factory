<!-- coderabbit-ai-generated:v1 -->

# E2E-007 · Gate B destination approval packet

**Operational verdict: BLOCKED.** The intended distribution destination and
responsible destination owner are **unverified and unselected** for this
program. The released artifact format in E2E-006 is a local Python CLI
fixture. `local-python` is a target, not a destination; Portal Runner's
product entry is not authorization for an E2E destination. Portal Marketplace
has [separate intake and publication controls](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/docs/engineering/MARKETPLACE_SELLER_INTAKE.md#L5)
and is not selected by that evidence. No destination was contacted.

## F1 — Select the destination and approve the verifier

| Responsible party | Required decision or approval | Technical prerequisite and evidence | Unblocks |
| --- | --- | --- | --- |
| MAX Founder, program decision authority | Name the intended nonproduction destination and appoint its responsible owner. Specify whether this exercise ends at accepted or published-in-sandbox. The latter needs separate explicit permission. | Recorded decision naming destination, owner, target profile and intended completion condition. No identity or endpoint is inferred from a product name. | Routing F2/F3 and the destination profile decision. |
| Named destination owner and environment owner (unverified) | Approve isolated sandbox, synthetic artifacts and cases, eligible test account reference, and read-only evidence retrieval. Approve fixture provisioning/submission separately if needed. | Versioned provider contract, approved invocation and audience, trusted outcome issuer, time window, explicit no-production/no-paid-resource limits, and documented evidence custody and retention. | Adapter binding and provider-backed checks after authorization. |
| Authorized distribution decision maker under AUTH-4 (unverified delegate) | Scope any permitted submission or sandbox publication to the exact job, recipient, package, action and time; identify any applicable AUTH-3 resources separately. | Current scoped authorization reference with expiry and revocation procedure; grant approved by its actual issuer. No gate decision creates this grant. | A sanctioned synthetic destination outcome, if a pre-existing approved receipt is unavailable. |
| Factory integration maintainer and destination evidence custodian (appointments pending) | Review how destination states, declarations and eligibility map to the Factory profile. Approve evidence lineage and failure handling. | Versioned mapping and test vectors for exact receipt correlation, expiry, wrong destination/package and unauthorized or incomplete outcomes. | F3 qualification and review. |

**Approval return:** destination identifier and owning person/team; isolated
sandbox reference; approved test account/issuer references (no secrets);
connector and contract version; synthetic job/release/build and pinned profile;
allowed action boundaries; zero-spend limit; actor/audience; validity window;
revoker and audit location; expected positive and negative outcome IDs or
owner-controlled procedure to obtain them; explicit completion condition.
Incomplete fields block dispatch. No approval is issued by this packet.

## F2 — Factory adapter checklist

- Bind only an owner-approved `DestinationEvidenceSource.read_current(scope)`
  implementation. This is a Factory interface, not a proposed provider endpoint.
  Deny unavailable sources; no fallback to a local fixture.
- Construct the exact
  [DistributionScope and VerifiedDistributionSnapshot](../src/factory/runtime/distribution.py):
  job, product, release candidate, build, platform, profile version,
  destination, and SHA-256 of the exact destination package bytes. Bind the
  package to its verified manifest and released candidate; no filename-only
  equivalence or reuse of a previous candidate's outcome.
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:8dc731765924ffa97bf863fa7a484ac338b0985fe3c67aaf1c88157a1a936d2e -->

- Verify destination package rules, account eligibility, declarations or
  reviewed non-applicability, actual AUTH-4 evidence and any required AUTH-3,
  issuer and revocation status, approval time relative to the authorized action,
  and current policy. Pin the completion policy version and assert that the
  allowed outcome matches the owner-approved profile for this destination.

<!-- /coderabbit-ai-generated:v1 -->
- Verify submission and provider outcome refer to the same submission ID,
  destination and scoped artifact; check authentic issuance, observation time,
  expiry and immutable references. Record source actor/issuer, verifier,
  scope, decision, observation interval, response/evidence IDs and audit
  location. Treat replay across candidates and ambiguous state as failure.
- Retain independent product and distribution decisions under
  [completion requirements](standards/gate-qualification-requirements.md).
  The current evaluator trusts the configured verifier to authenticate and
  normalize provider evidence. It does not perform provider I/O on its own and
  does not grant submission or publication rights.

| Normalized state | Evidence required | Can pass Gate B? |
| --- | --- | --- |
| Packaged | Manifest and digest for assembled package. | No. |
| Validated | Destination-specific validation tied to those exact bytes. | No. |
| Submitted | Authorized request and matching destination submission receipt; processing stays separate. | No. |
| Accepted | Attributable positive decision for the matching submission. | Only if accepted is the approved exact condition and all other evidence validates. |
| Rejected | Attributable negative decision and reason. | No. Preserve the rejection. |
| Published | Explicit publication outcome for the same submission and target. | Only if published is the approved exact condition and all other evidence validates. |

Alternate provider state meanings must be mapped and approved before testing;
the existing evaluator compares the normalized state with the exact required
state. No upload, acceptance or successful HTTP response proves publication.

## F3 — Procedure after owner approval

1. Prefer read-only reconciliation of an owner-supplied approved synthetic
   receipt for the exact candidate. Confirm environment isolation, authority
   and scope before use. If approval provides for a new sandbox submission,
   only the authorized owner/executor carries it out and returns the receipt.
2. Validate package and digest; obtain the trusted verifier observation. For
   the configured accepted or published condition, verify the evaluator returns
   approved with matching scope, submission ID, observation window and audit
   references. Independently check Gate A evidence for that build.
3. Repeat with approved read-only fixtures for packaged, validated, submitted,
   processing, rejected, and wrong terminal state. Verify they stay distinct
   and cannot pass. Check wrong digest, candidate, target/profile, destination,
   mismatched submission ID, stale or future observation, unverified issuer,
   denied/revoked authority, and unavailable verifier; each must fail closed.
4. Have the destination owner review the trace from grant through outcome.
   Record account and declaration disposition, verified artifact, exact policy
   condition, observation and evaluator decision. Do not promote readiness
   until this trace is reconciled with the same Factory job.

Existing [evaluator tests](../tests/test_distribution_evidence.py) are local
contract checks only. No provider-backed F3 verification was run.
