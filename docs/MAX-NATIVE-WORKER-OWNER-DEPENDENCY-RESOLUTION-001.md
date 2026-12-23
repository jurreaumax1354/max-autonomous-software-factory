<!-- coderabbit-ai-generated:v1 -->

# MAX-NATIVE-WORKER-OWNER-DEPENDENCY-RESOLUTION-001

**Overall: BLOCKED.** Owner roles and handoffs are documented. No named appointments, dispatched requests, owner responses, authenticated worker registrations, or execution grants were evidenced. Approval and rejection counts are both zero. “No response available” means no response was supplied for review; it does not mean an owner ignored a delivered request. AAB, APK, and iOS native manufacturing remain blocked.

Baseline: `687bfe622b7f8121352b56ef7ae6f03091575b87`. Branch: `TASK/MAX-NATIVE-WORKER-OWNER-DEPENDENCY-RESOLUTION-001`. Peak concurrency: four (coordinator and three read-only workstream agents), out of a target of twelve. The predecessor [worker access assessment](MAX-NATIVE-APPROVED-WORKER-ACCESS-QUALIFICATION-001.md) supplies the verified inventory. This package carries its technical evidence forward without repeating environment discovery or builds.

| Workstream | Accountable role or disposition | Evidence and next decision |
|---|---|---|
| 01 Android | Android infrastructure owner; appointment unassigned | WS01/06: attest an approved existing worker, or propose a distinct route for later authorization. |
| 02 Apple | Apple infrastructure owner; appointment unassigned | WS02/07: identify an approved Mac, stable Xcode build, and private access route. |
| 03 CI/CD | Runner pool administrator and Factory repository access owner; provider/appointee unverified | WS03: identify runner group, immutable image, project allowlist, available capacity, and approved nonpublishing submission and readback. Ubuntu selectors do not prove Factory access. |
| 04 MII | MII lifecycle owner and Factory worker adapter owner | WS04: decide versioned authenticated native submission, status, result, cancellation and recovery. The [local adapter](../tools/mii_worker.mjs) consumes existing artifact evidence; it does not dispatch native builds. |
| 05 Governor | Governor and manufacturing authority owner | WS05: approve the provider boundary separately from any job grant; independently verify scope, expiry and revocation. AUTH-0 readiness and applicable AUTH-1/2 decisions are required; AUTH-3 is separate where applicable, and AUTH-4 is never implied. |
| 06 Registration | Factory execution security, platform operators and Governor | WS08: verify worker identity, approved image, toolchain, transport, unique assignment/lease generation, expiry, quotas, isolation, teardown and confirmed stop. |
| 07 Android capability | Android owner and independent Factory verifier | WS06 copied unchanged. Verify JDK 17, SDK 35, build tools 35.0.0 and D8/AAPT2; pin bundletool 1.18.2 for Play and verify alignment for Direct. |
| 08 Apple capability | Apple owner and independent Factory verifier | WS07 copied unchanged. Independently verify approved stable Xcode build, SDK, Swift, frameworks, arm64 device target, and unsigned app inspection. IPA export has a separate signing boundary. |
| 09 Runtime | Android lab and Apple test-device owners | WS10: separate device/simulator access, installation authorization and artifact-bound runtime evidence. |
| 10 Custody | Factory evidence custodian and Governor acceptance owner | WS05/09: pin source, plan, recipe, worker, environment, execution, logs, inspection and artifact. Require single-use acceptance ordered against revocation or an equivalent authoritative receipt; reconcile uncertainty before retry. |
| 11 Response register | Coordinator records decisions; no issuing authority | Local inputs contain no owner submissions. Approval and rejection remain unrecorded. |
| 12 Closure | Coordinator | Three native rows are blocked. The original Web/PWA rows and pinned artifacts were verified unchanged. |

## Decision and intake sequence

Start Android, Apple, CI, MII, Governor, device and custody handoffs independently. CI is conditional on the selected route. Resource review joins the selected worker and independent capability evidence. Record any proposal to provision new infrastructure separately from an approved existing worker.

Keep named appointment, request delivery, response outcome, verification and readiness as distinct fields. The current rows are `UNASSIGNED` for named appointment, `AWAITING-OWNER` for prepared handoffs, and `BLOCKED` for execution. With authentic evidence, record `OWNER-APPROVED` or `OWNER-REJECTED` for the exact decision scope. Preserve each response with independently authenticated origin, issuer, authority basis, target, environment, validity, revocation and evidence digests. Retain denials and conflicts as history; do not overwrite them. Record `RESOURCE-VERIFIED` only after independent identity and capability checks; `AUTHORIZATION-VERIFIED` only after independent verification of a fresh scoped job decision for that exact worker and assignment. Promote to `READY-FOR-EXECUTION` only when both gates match and remain current and the governed dispatch path is approved.

The [existing intake procedure](owner-evidence-intake-001.md) governs authenticated receipts, independent review and custody. Its existing packet allowlist does not automatically cover native decisions. An authorized custodian must establish applicable native scope through controlled policy review before accepting such a decision. No intake policy or operational code changed.

## Verification

The attached assembly script checks the independently pinned predecessor ZIP and member checksums before projecting the register, verifies prior artifact hashes, preserves browser rows, and stops if staged submissions appear. It is an evidence projection for the current empty intake, not an approval verifier. Native execution, device qualification and remote authentication remain blocked. No manufacturing or application tests were needed for this documentation and evidence change. The configuration remains disabled, nonproduction, zero spend and external distribution false.
