<!-- coderabbit-ai-generated:v1 -->

# Operational Integration 001 — approval and authority register

The Founder directive **MAX-FACTORY-OPERATIONAL-INTEGRATION-APPROVAL-001**
supports the three integration tracks and bounded local verification. That
message is the only new approval reference verified for this package.
The pinned integration checkout is `jurreaumax1354/max-portal` at
`ce6db3fe13bb40dea03a7717b33733520214f553`; a read-only Git ref lookup
confirmed that its remote main matched. No additional staged owner approval
or connection record was present in the supplied workspace inputs. That
does not establish absence of approvals held by the owning systems.

| Track | Required authority | Verified approval | Exact remaining evidence |
| --- | --- | --- | --- |
| A · BEEMAX | BEEMAX operator, Portal environment owner and Governor/manufacturing authorization owner | Founder track approval | Owner-approved isolated Python Factory command, caller and status/result readback; verifiable appointments, deploy/contract revision and version; current Governor decision for preselected job and scoped actor/executor/action/workspace. |
| B · ICV | ICVS operator, private execution environment owner, Governor | Founder track approval | Binding-approval and environment identity; real eligible registry identity, capability, active scoped assignment and lease; attributable result readback and scope/deny/expiry/revocation trials. |
| C · Gate B | Founder selects destination; destination/environment owner approves verified readback | Founder track approval only; no selection | Named destination and completion rule, compatible package/profile, owner-approved evidence source and isolated trust binding, test receipt and current observation window. |
| Distribution action | Existing authorized AUTH-4 issuer, plus AUTH-3 where applicable | None verified or invoked | Actual issuer's scoped and revocable approval for specific action, job, actor, package, recipient and time. Neither Gate A nor Gate B issues authority. |

## Existing authorization interfaces

Portal uses a [Governor-scoped product grant and fence](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/factory-authority.ts#L5).
The Factory's existing [authorization boundary](../src/factory/runtime/authorization.py)
requires a current exact job, project, principal, executor, action and
workspace decision before a protected action. Neither source defines a
lossless cross-system action-grant connector for the proposed trial.
The [Factory runtime](../src/factory/runtime/local.py) and its pre-action
checks are preserved. No self-issued grant, credentials, external request or
new operational provider was required for the local checks.

Return existing approvals and their verified owner/subject references if
already recorded. For unfilled approvals use the exact prerequisites in the
[BEEMAX report](operational-integration-001-beemax.md), [ICV report](operational-integration-001-icv.md)
and [Gate B report](operational-integration-001-gate-b.md). The
[prior dependency register](e2e-007-dependency-closure.md) supplies the
appointment, stop and audit routing. No request was delivered externally.
