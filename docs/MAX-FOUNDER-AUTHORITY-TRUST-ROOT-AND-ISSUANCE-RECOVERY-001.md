<!-- coderabbit-ai-generated:v1 -->

# MAX-FOUNDER-AUTHORITY-TRUST-ROOT-AND-ISSUANCE-RECOVERY-001

**Verdict: BLOCKED.** The inspected source establishes a Portal staff authentication and Governor product grant path. The canonical MGO contract, signed-decision protocol, and `MAX-FOUNDER-AUTHORIZATION-001` document were unavailable. The production Founder principal, trust root, issuance interface, registry and readback could not be independently verified.

## WS01–WS02 — Authority architecture and Founder authentication

| Path | Source evidence | Qualification |
|---|---|---|
| Founder principal → MGO issuance → authoritative registry → independent readback | No canonical repository path, approved deployment locator, or authenticated evidence was exposed for this chain. | BLOCKED |
| Portal staff authentication → Governor product authorization → Portal execution fence | Portal-OS1 `apps/worker/src/access.ts::staffIdentity`, `staff-jwt.ts::verifyStaffJwt`, and `factory-authority.ts::{factoryGrant,factoryAuthorized,factoryFence}`. Staff authentication resolves a configured identity; the JWT path checks subject and role against a current D1 staff session. Governor product grants require a matching active Governor session. | Source verified; Portal grant/fence behavior tested with synthetic SQLite records. Live staff login and Founder identity binding unverified. |
| Factory inbox → scoped job decision → protected action | [GrantResolver](../src/factory/runtime/bemax_interop.py) and [provider boundary](../src/factory/runtime/authorization.py). | Offline synthetic qualification; production binding unavailable. |

The accountable verification role must come from the governing authority or its designated identity custodian. An independent verifier needs the authenticated principal's stable identifier, issuer and audience, an attributable authentication event, and an authoritative role or delegation record. A chat identity, display name, typed declaration or Portal Governor role does not establish a Founder principal. No authenticated Founder appointee or independent identity verification officer was identified.

## WS03 — Trust-root ownership and administration

**BLOCKED.** The authorized security administrators, administrative interface, production trust domain and active public verification key record were not identified. Portal staff JWT verification and the existing Factory [owner attestation policy](../config/owner-attestations.json) are scoped to their own boundaries. Neither establishes a production MGO trust root.

The MGO security authority must supply the approved custodian and administrator delegation, authoritative public trust metadata identifying active issuers and key IDs, and evidence of the existing enrollment, rotation, revocation and recovery procedures. The evidence must show how a separate reviewer verifies current status, previous key validity and withdrawal propagation. This is a request for approved public verification material and procedure references. No private key or live credential is needed for the review.

## WS04 — Authenticated issuance contract

**Proposed evidence requirements pending recovery of the canonical protocol.** No receipt format or wire endpoint was inferred. The authorization document was unavailable, so its canonical bytes, digest and scope are **not verified**. Obtain the versioned document and the issuer's existing canonicalization or byte-preservation rule; compute SHA-256 independently against the registered digest.

An independently verifiable receipt must bind the document ID, version and digest to the authenticated Founder principal and authority basis; issuer, authority environment and intended audience; exact scope and exclusions; issuance, effective and expiry times; signer/key reference and current trust status; receipt ID, revocation and audit references. Verify the receipt using the recovered protocol and an independently controlled trust reference. Reject absent, altered, expired, revoked, or mismatched evidence. Founder authority does not establish an individual worker lease or destination-specific Governor decision.

## WS05 — Authorization registry and verification

**Founder registry: BLOCKED.** Existing Portal product authorization writes markers into `security_audit`, resolves them against `staff_sessions`, and fences its own protected writes. `apps/worker/src/routes/security.ts` exposes Portal security audit readback; that route is no evidence of a Founder authorization registry. The Factory's [intake and review ledger](owner-evidence-intake-001.md) is evidence custody and cannot issue authorization.

Recover the authoritative interfaces for registration, independent readback, revocation status and audit history from the registry custodian. No live registration was attempted. A separately authenticated readback must return the exact document digest, receipt/issuer references, record ID and revision, current state and expiry/revocation information. Compare verified scope dimensions before acceptance: the registered repository, job/assignment, permitted operations, destination, environment, validity window, resource limits and exclusions must stay within issued authority. Reject unsupported or ambiguous scope, mismatched evidence and unverifiable status. Readback of a write response or a copied reference is insufficient.

## WS06 — Factory consumption

Reuse the existing resolver/provider boundary. Resolve the reference to an approved provider and verify source, issuer, trust, scope and current status before it can inform a scoped Governor decision. Check the request's job, project, principal, executor, action and resource before protected work. Revalidate current authority and assignment before accepting results. If the provider or revocation check is unavailable, deny. An independently verified Founder reference is an upstream constraint; it does not replace destination- and job-specific Governor authorization, enable native dispatch, or authorize credentials, spending, signing or distribution. [Existing Governor bridge](governor-factory-authorization-bridge-001.md).

## WS07–WS08 — Security qualification and disposition

| Check | Evidence | Result |
|---|---|---|
| Missing, expired or wrong Portal issuer session; revoked origin/review session | 4 tests of actual Portal product grant and fence functions in local SQLite. Staff JWT verification is stubbed out by this harness. | PASS — local |
| Missing, substituted, stale, revoked or mismatched decision claims; provider unavailable | 7 Governor bridge tests with synthetic decisions. | PASS — local |
| Untrusted, mismatched or missing approval evidence; expiry and revocation | 14 offline attestation tests. They reject unsupported authority and an untrusted review record. They do not verify an MGO signature. | PASS — local |
| Founder-specific identity proof, signature verification, registration readback and revocation | No canonical protocol, trust root, authoritative service or authenticated reference was available. | BLOCKED |

Workstreams WS01–WS06 are blocked for production. WS07 passed the available local checks; production qualification remains blocked. WS08 completed this report and the evidence register.

| Required owner role | Exact dependency |
|---|---|
| Founder authority / MGO contract custodian | Canonical decision protocol, authorization document and approved source or read-only locator; authoritative principal/role binding. |
| MGO security authority | Named administrator and independent verification roles, approved enrollment and key lifecycle procedures, public trust metadata and status. |
| Issuance and registry custodians | Approved service and versioned interfaces; authenticated redacted issuance receipt and independently obtained registry/readback, revocation, and audit evidence. |
| Governor and Factory integration owners | Approved binding translating the verified Founder reference into a separately authorized, scoped Governor job decision with current status checks. |

## Inspection and execution boundary

Factory starting HEAD: `74f328ee76f37ba5b642eeb62a5dd100ffd4d48a`. Actual assigned branch: `coderabbit/create-private-factory-repository/406cf6be`; the requested work package ref was not present. Portal-OS1 source inspected at `7205d487557dbe105c9640faceef37fdbd2e88aa`, with a read-only historical search of the local Portal recovery mirror. There were no staged records for the canonical authorization or MGO. The selected cloud Preview was unavailable (no running shared browser and no registered service). No alternate browser was used.

Read-only authority inspection and existing nonproduction tests were the only qualification activities. No authority or registry operation, trust-root or key change, signing, native dispatch, native build, spending, production activation, distribution, push, merge or release occurred. Governance remains disabled and nonproduction, with zero spending and external distribution off.
