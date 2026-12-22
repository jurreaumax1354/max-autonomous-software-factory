<!-- coderabbit-ai-generated:v1 -->

# MAX-FACTORY-ATOMIC-AUTHORIZATION-ACCEPTANCE-001

**Local synthetic enforcement only. Distributed validity: PARTIAL.** Based on Factory b8543b32e1bd23b0001df5514e1e6dc14ff8339c and Portal-OS1 7205d487557dbe105c9640faceef37fdbd2e88aa. The [Governor bridge](governor-factory-authorization-bridge-001.md) is still an offline fixture.

## What constitutes acceptance

Previously [LocalFactory.run](../src/factory/runtime/local.py) logged an inspection result during qualification, wrote manifest.json directly in package and recorded Gate A in complete. Those were separate writes. The inspection event is intermediate provenance, never delivery permission. There was no durable acceptance transaction.

[Acceptance v1](../src/factory/runtime/acceptance.py) uses one POSIX job directory and no service or schema. It assumes a trusted single Factory writer for the job, a private local filesystem with exclusive hard links and directory fsync, immutable fixture assignment and all mutable synthetic authority changes participating in the same LocalFence. No cross-host lock is implied.

1. Validate the tested archive, scaffold bytes, delivery files and, when assigned, the independently inspected result. Prepare manifest bytes in memory. HANDOFF.txt and build output are unaccepted working evidence.
2. After validation, repeat the existing package permission check. The normal provider path calls [check_provider](../src/factory/runtime/authorization.py) on a fresh request for this exact job, project, package executor and workspace. Reusing a stage decision ID blocks acceptance. Match the Bridge v1 observation to that decision and the actual product, version, tier, target, scaffold and assignment. Check the same active lease, task, environment and expiry again. No fence means no commit. The legacy frozen test permission and other regression fixtures opt into the local guard only; they do not prove Governor scope.
3. Compare the generation captured at job start under the synthetic provider lock. Changes including withdrawal followed by restoration invalidate the attempt. Recheck the audit head, assignment and UTC deadline before the exclusive link and again after directory sync. A prepared file is fsynced and linked once as acceptance.json. No overwrites. This is the local linearization point for the decision and result together. The clock is sampled, not locked: if expiry occurs across the filesystem operation, the postcheck withholds confirmation and no manifest follows.
4. Append and fsync the acceptance acknowledgment with the transaction ID and SHA-256 of the exact file. Only after that confirmation, under the same guard, recheck the commit, files and validity and exclusively publish manifest.json; sync the directory, then append manifest_committed. Failure after publication may leave a committed manifest without a completed gate. Never infer success from either file.
5. Independently authorize complete, verify manifest bytes and the linked audit, then record Gate A with the same transaction. A denied complete can leave a previously accepted package but never a passed gate. [Inbox readback](../src/factory/runtime/bemax_interop.py) and [Gate B-SIM verification](../src/factory/runtime/sim_distribution.py) require COMPLETE reconciliation. Older packages without this evidence require a new authorized run; do not backfill. Copies retain the recorded job identity. Retargeting requires new acceptance. Neither acceptance nor simulation grants AUTH-3 or AUTH-4. Gate B-EXT stays blocked.

## Record and recovery

The acceptance.json envelope binds version 1, synthetic flag, unique transaction, job, UTC accepted_at (proposal time immediately before persistence), local_generation and expires_at. Authorization holds the exact package request attribution and decision/evidence references; the bridge observation adds issuer, principal, repository, revision, permitted actions, assigned ICV, environment, limits, revocation and request correlation. No Governor epoch exists in this fixture. Local-only paths lacking these claims must not be interpreted as Governor decisions.

Result fields include product/project identity (equal in this fixture), scaffold, tier, target, version, inspected result and assignment, artifact name and SHA-256. result_sha256 hashes sorted JSON; manifest_sha256 binds exact intended bytes. audit_bytes and audit_sha256 pin the precommit prefix; the next audit entry pins the record digest, avoiding a circular hash. The report pins the final audit. These are local integrity checks, not independent custody or protection against a privileged rewrite of all files.

Run from Factory after stopping the affected local attempt:

```sh
PYTHONPATH=src python3 -m factory.runtime.acceptance /path/to/original/job-directory
PYTHONPATH=src python3 -m unittest discover -s tests -p test_atomic_acceptance.py -v
```

The CLI is read-only and exits zero only for COMPLETE. Preserve the entire directory and checkpoint its digest independently before further investigation.

| Reconciliation state | Operator disposition |
|---|---|
| UNACCEPTED | No commit. Keep output isolated; inspect task_failure and acceptance_failure when available. |
| COMMIT_UNCONFIRMED | Link observed without matching durable acknowledgment. Freeze; compare authority history and storage receipts. Never retry the same transaction. |
| COMMITTED_INCOMPLETE | Confirmed acceptance but package or gate incomplete. Do not reconstruct or release. |
| MANIFEST_COMMITTED | Manifest and audit linked but no final report. Withhold delivery. |
| INCONSISTENT | Quarantine changed, missing or contradictory evidence. Obtain independent custody review. |
| COMPLETE | Local Gate A evidence reconciled. Reauthorize any read or further action independently. |

After interruption, preserve orphan .pending-* files as untrusted evidence. Reconcile by job, transaction, audit, decision, assignment and artifact digests. Never repair by renaming a temporary file, adding an acknowledgment or inferring a grant. Require fresh authority and a new attempt identity for any subsequent execution. The [fault suite](../tests/test_atomic_acceptance.py) exercises pre/post refresh, link failure, lost acknowledgment, postcommit interruption and each manifest transition. It models process interruption and restarts the reader; it is not a physical power-loss test.

**Residual race:** a remote authority or assignment service can withdraw permission between its last observed response and local persistence without changing the local generation. The lock only orders participating synthetic mutations. A blocked provider call must be bounded by its connector; a raised timeout is denied. Require an owner-supported conditional commit or equivalent linearizable acceptance receipt tied to the exact decision, result and withdrawal state, plus durable replay and independent custody, before any operational binding. See the [owner register](operational-connection-readiness-001.md).