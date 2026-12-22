<!-- coderabbit-ai-generated:v1 -->

# MAX-FACTORY-OWNER-APPROVAL-ATTESTATION-001 — offline contract v1

**Framework: locally tested. Connection: BLOCKED. Activation: DISABLED.** No owner evidence received. The [single decision register](operational-connection-readiness-001.md) links the six prepared requests. The [policy](../config/owner-attestations.json) pins their roles, evidence names and reviewed source baselines; it is not a grant store. No workflow sends requests.

## Intake and trust boundary

1. Keep the checkout and its policy under independent change control. Start with the packet corresponding to each owner key. Only after actual dispatch may the custodian record a dispatch_reference using a separately reviewed local change. Do not issue or request operational credentials here.
2. For each review round assemble an immutable directory outside the checkout. Place a JSON array of current owner claims in records.json and each referenced evidence file directly beside it under the lowercase SHA-256 of its raw bytes, without extension. No symlinks, external retrieval or embedded keys. Keep the original authenticated export as decision evidence; the JSON record is its normalized index. Preserve earlier rounds, including denials. Never resolve conflict by dropping an inconvenient record.
3. An appointed verifier independent of **all** approvers must retrieve originals from the owning systems through already authorized channels. Confirm authenticated person and canonical identity (including aliases), appointment, role, system, exact repositories and deployments, endpoint, environment, scope, exclusions, validity, live revocation status and evidence bytes. Verify each joint signatory and that the named responsible person holds the joint mandate. Check each delegation link with the delegator: authority to delegate, narrower or equal permissions, effective dates, revocation and absence of self-delegation. Require every link to cover the entire claimed window. If delegation authority is unresolved, withhold confirmation; see [reserved decisions](governance/founder-decision-register.md). No seed, test result, general support, Founder track approval or Git authorship substitutes for this process.
4. The verifier creates the separate review snapshot below and independent evidence of the checks, including its own appointment, independence, signed review and status sources. A separate Factory custodian must verify the snapshot's provenance, signature or authenticated delivery and freshness with the appointed reviewer, then pin the SHA-256 of the exact snapshot bytes as review_sha256 through protected policy review. Store the snapshot by digest in the intake directory. **Never derive the trusted pin from the owner bundle.** The CLI accepts no trust override. The checked-in pin is null. This offline checker validates previously authenticated evidence by digest; it cannot authenticate humans, establish appointments or query live revocations. Trust requires protected policy custody and a reliable UTC clock.
5. On withdrawal, conflict or changed implementation, freeze reliance immediately. Invalidate the pin, preserve the old record, obtain current revocation evidence and replace the entire snapshot under the same controls. Report withdrawal with REVOKED, never by editing a signed claim. Refresh before any later decision and after expiry; no assumed freshness beyond the observation. Resolve conflicting IDs or decisions by obtaining an explicit owner disposition identifying superseded records, retained in independent evidence. Do not auto-renew or apply last-write-wins.

## Owner record v1

Exact JSON object. Unknown or missing keys are rejected. References are opaque ASCII identifiers of 1–128 characters, starting with a letter or digit and continuing with letters, digits, colon, underscore, dot or hyphen. Use references for protected values, not their contents. Timestamps are ISO 8601 UTC ending in Z, with exclusive expiry.

| Fields | Requirements |
| --- | --- |
| version, id, owner | Integer 1, globally unique decision reference, one policy owner key |
| system, role, interface | Exact policy strings for that key; capability is the policy action bound in scope.permission |
| approver, authority_basis | Canonical authenticated person ID in person: namespace, lower-case identifier; independently corroborated appointment or delegation reference. Fixture markers are rejected; namespace spelling is not proof. |
| repositories | Exact policy map of repository → full commit for both participating implementations. References cover the accepted integration code before this offline tooling. Rebaseline all affected packets and reviews when relevant code changes. |
| environment, endpoint | Literal nonproduction and exact service endpoint identity reference, not an address or secret |
| scope | Object with environment_id, project, job, permission and bindings. First three are the same proposed trial identifiers for all six owners. permission equals the packet action. bindings contains exactly the owner section of the [disabled profile](../config/nonproduction-readiness.json) **without approval**, fully populated with references. The governor grant field identifies the proposed scope file, never an executable grant. If repeated, environment_id, project and job must agree. Factory endpoint must match bindings.endpoint. |
| exclusions | Ordered array: production, spending, external_distribution, activation, grant_issuance |
| evidence | Object of digest references named identity, authority, decision, revocation plus all five owner-specific names listed in the packet. Distinct nonempty artifacts, one digest per field. |
| issued_at, expires_at, revocation_method | Valid start and end, plus reference to responsible revoker and procedure |
| decision | APPROVE or DENY. An owner cannot supply verification fields. |

The consolidated attestation is the owner record plus its review and derived register row linked by record_sha256. The [verifier](../tools/owner_attestations.py) computes this identifier over the ASCII JSON serialization using Python json.dumps with sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False. Use its fingerprint function to avoid differences. Evidence files and the review snapshot use raw bytes, not this normalization.

## Independent snapshot and derived register

Exact snapshot fields: version (integer 1), verifier (canonical person ID), verified_at, valid_until, context (environment_id, project, job), records (object keyed by the subset of owners actually reviewed). Each review entry contains exactly:

- record_sha256, approver and authority_basis bound to the original record;
- authority_until, the earliest expiry in the verified authority chain;
- verification_evidence, digest of separate independent evidence; and
- status, CONFIRMED only after all required checks, or REVOKED for a withdrawn decision.

The review cannot predate issuance. A stale snapshot or self-review invalidates the batch. A valid snapshot cannot override an expired owner decision. For a denied decision, verification authenticates the denial only. The output carries verification, verifier, verified_at, expiry, revocation observation and deficiencies independently from state. A name is output only after independent confirmation.

| State | Interpretation |
| --- | --- |
| NOT_REQUESTED / REQUEST_PREPARED / AWAITING_OWNER | Missing packet / packet exists without dispatch evidence / sent or returned for a valid decision |
| OWNER_APPROVED_UNVERIFIED | Structurally complete approval with hashed evidence, missing or failed independent confirmation |
| VERIFIED | Independently pinned confirmation within scope and time; no activation power |
| DENIED / EXPIRED / REVOKED | Negative disposition / window closed / withdrawal confirmed. All block clearance. |
| CONFLICTED | Multiple submissions for one group, reused ID or incompatible joint profile. Hold for explicit reconciliation. |

## Operation and result

From Factory, with Python 3.11+:

~~~sh
PYTHONPATH=src python3 -m tools.owner_attestations
PYTHONPATH=src python3 -m tools.owner_attestations /path/to/immutable-intake
PYTHONPATH=src python3 -m unittest discover -s tests -p test_owner_attestations.py -v
~~~

Without an intake directory, assess packet preparation only. Archive the resulting JSON with the checkout revision, input hashes, review pin, run time and exit code under restricted custody. Exit 1 means incomplete or negative; exit 2 means invalid intake, policy or review. Exit 0 means six owner confirmations agree with the disabled profile rules. The in-memory projection checks audience and issuer separation; no profile is saved. The output always reports operational_authorization NOT_VERIFIED, operational_connection BLOCKED and activation DISABLED. An independent subsequent package must verify actual authorization, current provider decisions and all runbook prerequisites. This tool has no activation path.

**Execution evidence:** 14 [offline tests](../tests/test_owner_attestations.py) passed using temporary data only. Prior 119 chain and eight readiness results remain applicable; no live service check or synthetic manufacturing rerun. No independent snapshot pinned, no approvals verified, no requests dispatched.
