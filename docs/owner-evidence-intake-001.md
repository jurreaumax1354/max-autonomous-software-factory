<!-- coderabbit-ai-generated:v1 -->

# MAX-FACTORY-OWNER-EVIDENCE-INTAKE-AND-VERIFICATION-001

**Offline framework qualified with synthetic tests. Actual decisions verified: 0/6.** No packet was sent. No human, delegation, service or grant was authenticated in this exercise. The [six-owner register](operational-connection-readiness-001.md) remains blocked and activation disabled.

## What is trusted

[Owner intake](../tools/owner_intake.py) wraps the [v1 contract](owner-attestation-001.md) and [existing verifier](../tools/owner_attestations.py). It uses the same packet IDs, evidence roles, approved baseline revisions, expiry and scope checks. The hashes distinguish original bytes from normalized records. They establish integrity against a trusted reference, not who signed the bytes.

Protect the checkout, clock, custody directory and checkpoint log separately from the sender. Only an independently appointed custodian may admit authenticated channel receipts, reviewer appointments and reviews through controlled policy changes. Verify signed exports or authenticated delivery with each issuer, canonical person identities including aliases, appointments and revocation status out of band. No trust-on-first-use, owner-provided key or CLI trust override. Do not accept a bare statement, screenshot, commit, employee title or successful test as authority. Keep originals and proof of these checks under restricted custody. If an issuer, mandate or delegation cannot be verified, withhold the pin. No new authority is created.

## Intake envelope v1

One UTF-8 JSON object per file, at most 8 MiB including base64. Duplicate keys, extensions to the schema, and extra or missing evidence roles are rejected. All timestamps use UTC ISO 8601 with terminal Z; all digests are lowercase SHA-256 hex. See [role requirements](../config/owner-attestations.json) for the authoritative interface, scope and evidence lists.

| Exact field | Meaning |
| --- | --- |
| version | Integer 1 |
| packet, packet_sha256 | One of beemax, icvs, portal, governor, sim, factory and raw digest of the corresponding unchanged packet file |
| submission_id, submitted_at, provenance | Unique opaque reference, submission time, authenticated channel/export reference |
| submitter | Canonical person ID; v1 requires the accountable approver directly. An intermediary cannot submit under their own identity. |
| record | Complete nested v1 owner decision including system, role, authority basis, implementation references, endpoint, environment, action, project/job bindings, exclusions, evidence references, window and withdrawal procedure. No reviewer fields. |
| artifacts | Map keyed by every distinct digest in record.evidence. Each value has exactly type and base64. Allowed types: text/plain or application/json. Use standard base64 of the original nonempty UTF-8 bytes, no line folding. JSON must parse; NUL bytes are forbidden. No paths, URLs, linked files or executable attachments. |

Keep original authenticated decision, identity, authority, revocation and the five packet-specific exhibits distinct. Preserve the exact submitted envelope even when rejected; its digest and the separately computed v1 record_sha256 are different references. The normalized record is reproducible from the nested record with v1 fingerprint. The intake tool never dispatches packets or fetches evidence. Missing, empty, oversize or unreadable input fails before admission; quarantine such files with the custodian. Structural rejection of a readable envelope is journalled without promoting the claim. Use the actual intake command, not the older standalone v1 comparison, for custody and current status.

## Controlled exports and pinning

Each custodian export is a JSON file named by the SHA-256 of its exact bytes in a separate private directory. Supply no secrets. Preserve raw bytes when transferring files. No named dispatches, reviews or appointments are preconfigured.

1. **Delivery.** After separately evidenced dispatch only, set the existing packet dispatch_reference to the digest of an authenticated object with packet, packet_sha256, dispatched_at and delivery_reference. Import via sync. No dispatch is inferred from a response. Check the chronology against independently held delivery logs.
2. **Receipt.** Before intake, independently confirm the authenticated channel, original submission digest, packet and submitter. In [intake policy](../config/owner-intake.json), receipts maps raw envelope digest to the digest of an independently authenticated receipt. Its exact fields are envelope (raw digest), submitter, provenance, authenticated_at and authenticator (a different canonical person). Required order: issuance ≤ submission ≤ authentication ≤ local intake. Never populate the map from a sender-supplied assertion. A missing or withdrawn pin cannot support verification. Rejected items stay in the audit; correct and resubmit through controlled intake.
3. **Reviewer.** Pin reviewer_appointment to the independent appointment export with reviewer, appointing_authority (a distinct canonical person), role equal to independent-owner-review, start, end and revoked (false). Confirm competence, delegated scope, active appointment and absence of conflicts with every owner and authenticator. Require valid appointment at review and assessment. The reviewer cannot be a submitter or receipt authenticator for any accepted item.
4. **Independent review.** Check the accountable person, authority chain, every joint mandate, technical implementation, complete trial bindings and environment directly against independent sources. Verify expiry and current revocation. Direct appointments still require confirmation that no delegation is relied upon. Produce a separate v1 snapshot and per-owner verification_evidence. In this workflow that digest identifies a structured review exhibit with exactly envelope, receipt, appointment (their digests) and checks. Checks contains identity, authority, delegation, implementation, scope, environment, revocation and independence. Each must be PASS, except revocation must be REVOKED for a withdrawal. Archive underlying findings with the independent issuer. Never substitute the sender's evidence for this exhibit.
5. **Review registration.** A custodian other than the sender validates the reviewer authentication and exhibit provenance, then pins the raw snapshot digest as review_sha256 in the existing v1 policy. Use sync, not receive, to admit review changes. Review must follow receipt and intake. A stale or unsupported review fences verification; investigate review_problem, deficiencies and conflicts. On revocation immediately suspend reliance, record a withdrawn snapshot and remove obsolete trust under change control. Do not reuse historical checkpoints as proof of current standing.

## Operator runbook

Run from Factory on POSIX with Python 3.11+. Use a fresh private directory outside the checkout, mode 0700, on a filesystem supporting locks, hard links, fsync and atomic rename. Replace path variables with custodian-controlled paths. Use one round per trial, retain old rounds; do not discard conflicts.

~~~sh
export PYTHONPATH=src
python3 -m tools.owner_intake init "$STORE"
python3 -m tools.owner_intake sync "$STORE" --custodian "$EXPORT" --checkpoint "$HEAD_DIGEST"
python3 -m tools.owner_intake receive "$STORE" --envelope "$SUBMISSION" --custodian "$EXPORT" --checkpoint "$HEAD_DIGEST"
python3 -m tools.owner_intake reconcile "$STORE" --checkpoint "$HEAD_DIGEST"
python3 -m unittest discover -s tests -p test_owner_intake.py -v
~~~

After **every** committed operation, including a rejected receipt, retain the new head in an independent append-only checkpoint log and use it as HEAD_DIGEST next time. Exit 0 means the command succeeded, not that approvals exist. Exit 1 means rejection or review problem; inspect the register even on exit 0 for denials, expiry, conflict and deficiencies. Exit 2 blocks processing on invalid or unavailable inputs, stale projections or custody damage. No operational permission can result from any exit code.

Each event captures time, policy and packet hashes, previous head, intake outcome, owner states, review references and derived register digest. The head is the v1 canonical fingerprint of the last event. ledger.json contains events, register and head. The CLI exports head and current register. Original blobs are content-addressed, read-only and never overwritten by the tool. Every update takes an exclusive lock, replays the existing ledger, stages immutable objects and atomically replaces the ledger only after successful validation. A crash before replacement can leave unreferenced files; quarantine them after reconciliation. Never infer acceptance from their presence. A crash after replacement requires comparing the latest event and previous checkpoint before acknowledging a new head. Reconcile before retrying; exact submission, record or original decision replay is rejected.

Reconciliation replays historical decisions at their recorded times, checks evidence, compares the projected register and evaluates current policy and time. A legitimate expiry or controlled policy change requires sync and another reconciliation. On unexpected divergence, isolate the store, preserve both copies, compare independent checkpoints and restore a verified backup with a witness. Never overwrite an inconsistent register to bypass failure. Local read-only files and hash chaining alone cannot stop a privileged writer rewriting the entire history; an externally protected checkpoint is required for rollback detection. A conflict requires explicit owner disposition and independent re-review in a separately preserved round.

## Qualification and limits

[14 synthetic tests](../tests/test_owner_intake.py) cover the six-owner lifecycle, malformed and unauthenticated input, scope and deployment mismatch, evidence integrity, unsupported review findings, cross-owner independence, stale review, withdrawal, expiry, conflict, duplicate and replay, interruption, restart and register or chain tampering. The real empty register reconciled byte-for-byte in a fresh process. Prior synthetic-chain and readiness evidence is historical and unchanged. No owner response was received. Operational authority remains NOT_VERIFIED: a separate authorized package must connect the existing Governor provider and independently verify current grants. The [disabled profile](../config/nonproduction-readiness.json) remains read-only to this workflow even with six matching approvals.
