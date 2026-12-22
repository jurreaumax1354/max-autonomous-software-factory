<!-- coderabbit-ai-generated:v1 -->

# MAX-FACTORY-GOVERNOR-FACTORY-AUTHORIZATION-BRIDGE-001

**Bridge v1: offline synthetic contract qualified. Operational translation blocked.** Factory baseline `01f1164c2f836250db22936ce75c0d2a99de0d14`; Portal-OS1 `7205d487557dbe105c9640faceef37fdbd2e88aa`. See the [implementation inventory and original SQL verification](governor-authority-verification-001.md). This is a consumer contract, not a new Governor endpoint, grant format or issuer.

## Authority and required evidence

Portal `apps/worker/src/factory-authority.ts` records a product, actor, role, session reference and timestamp with factoryGrant. factoryAuthorized checks current origin and applicable decision sessions and staff configuration; factoryFence checks session state at protected SQL writes. A product marker, a live session or a Boolean cannot establish an active AUTH-1/2 job decision. The Portal fence does not extend into Python.

Bridge v1 defines an exact, closed profile. [scope()](../tools/governor_bridge.py) is the executable synthetic specimen. All fields below are mandatory for this profile. No incoming request can choose the expected profile. For future real review, authenticate the issuer and the submitting peer separately, verify the manufacturing mandate and any delegation, and join independently verified owner evidence to the same decision subject, implementation, job and validity interval. Reject missing, conflicting or ambiguous joins. Owners can constrain and corroborate authority, never supply a missing Governor authorization.

| Exact match | Required translation evidence; gap in product Boolean |
|---|---|
| issuer, principal, authority, grant_reference | Appointed Governor issuer and authenticated authorizer, current AUTH-1 product scope and AUTH-2 autonomy. Actor and marker alone do not prove authority to delegate. |
| caller, audience, environment, request_id, correlation_id, request_sha256 | Authenticated BEEMAX caller and Factory endpoint in the approved namespace; integrity of the complete Submission fingerprint including acceptance criteria. Staff JWT audience does not identify Factory. |
| product, product_version, job, repository, revision, project, tier, targets | Immutable owner-approved repository revision and product-to-job mapping. The specimen uses a fixed synthetic repository and scaffold revision and deliberately equal product/project labels. Never infer equality for a real project. |
| actions, assignment | Exact action-to-executor map; request principal and executor must both match that stage. This profile requires the ICV lease including identity, workflow, step, capability and assignment. Separate execution principal from Governor principal. No wildcard, inherited repair or delegation. |
| limits, resource | One isolated job workspace, zero USD, no distribution, existing inspector input and timeout bounds. No operational compute, storage or service limits evidenced. Unsupported limits block translation. |
| issued, expires, observed, revocation_reference, revocation | Authenticated current grant and withdrawal source; expiry must also respect each session, delegation and lease. Only CURRENT is usable. No cross-system revocation channel verified. |
| provider, decision, source_decision, audit, source_audit, challenge | Independently pinned provider, attributable decision and audit locator bound to request, attempt and check. Portal event IDs alone cannot supply these relationships. |

## Enforcement and containment

1. [FactoryInbox](../src/factory/runtime/bemax_interop.py) resolves the host binding using GrantResolver.resolve. It compares peer, job and request fingerprint on submit/start/read. SyntheticResolver supplies only the preselected Queue Planner fixture. No operational fallback.
2. [SyntheticBridge.decide](../tools/governor_bridge.py) consumes the existing synthetic decision. Compare the full observation against the separate expected fixture, including exact JSON types, UTC times and attempt:sequence challenge. Intersect validity windows; never extend them. The two-minute attempt and five-second observation window are test bounds only. Repeated source references identify an action, not freshness. Each translated decision has its own attempt and sequence. [check_provider](../src/factory/runtime/authorization.py) independently checks the returned v1 ProviderDecision at the actual Factory boundary.
3. [LocalFactory](../src/factory/runtime/local.py) checks each stage. [Inspection.verify](../src/factory/runtime/icv_inspection.py) resolves the lease and checks authorization before dispatch and again after the isolated process returns, before the result is recorded. Package and complete are independently checked, then inbox result readback verifies the audit, report and artifacts. Mid-task withdrawal is contained at the next checkpoint, not by asynchronous preemption. A previously executed task conveys no right to acceptance.
4. Timeout, interruption, stale or replayed observation, missing binding, unknown withdrawal state or mismatch denies the check. The fixture stops that attempt on translation failure; abandon its workspace and reconcile before any fresh attempt. No resume from a prior allow. Production requires a bounded connector deadline, durable replay ledger, withdrawal propagation and an authoritative check atomic with acceptance. This harness does not demonstrate withdrawal after the last check but before a durable write.
5. AUTH-3 is independently required for external resources, credentials and spend. AUTH-4 separately governs real destination, account, version, target and action. Gate A is completion, MAX-SIM is the selected Gate B-SIM destination and Gate B-EXT is external evidence. None issues permission. No simulator or destination handler is attached.

## Redacted trace v1 and operator procedure

From the Factory root with Python 3.14 and Git, run:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -p test_governor_bridge.py -v
PYTHONPATH=src python3 -m tools.governor_bridge > /tmp/bridge-synthetic.json
```

The [tests](../tests/test_governor_bridge.py) exercise both positive and negative cases. The CLI accepts no owner data and uses a temporary local workspace. Exit 0 requires completed readback with a verified manifest. The temporary artifacts are removed; the trace is a digest record, not a durable artifact store.

- Envelope: trace plus sha256 of canonical trace JSON ([fingerprint](../tools/owner_attestations.py), sorted keys, compact separators, ASCII escaping, no NaN). Trace: version 1, classification SYNTHETIC_ONLY, operational false, random attempt ID, scope, acknowledged, ordered checks, factory_events, audit_sha256, result_accepted and nullable manifest/artifact path and SHA-256.
- Each check records sequence, UTC at, action, outcome and reason; valid scope adds a redacted AuthorizationRequest. Verified observations retain the joined fields above, evidence_sha256, normalized decision and audit references and valid_until on allow. A withdrawal records the revocation reference. Invalid evidence may be omitted; absence never indicates an allow. Factory events distinguish dispatch, acceptance check, result and failure. Correlate by decision ID and evidence reference, not event order alone.
- Compare all available observation digests, the trace digest and the separately retained audit head. Reject duplicate fields, stale checkpoints, unknown classification, changed evidence or missing decision links. A digest detects change only relative to a trusted pin. The fixture generates its own observations and comparison pins; this tests equality and lifecycle behavior, not authentication.
- For later owner intake, preserve the same trace fields with independently supplied opaque identifiers, never session secrets. Record genuine material separately as owner evidence through [intake and independent review](owner-evidence-intake-001.md); never relabel a fixture or import it as authority. Require an authenticated observation digest pinned outside the submission, appointment and delegation proof, current revocation checks and independent custody. The harness cannot consume live responses. Follow the [six-owner register](operational-connection-readiness-001.md) before any separately authorized connection work.

## Execution evidence

Seven bridge tests passed. The success trace contained 13 checks and a verified manifest. Withdrawal immediately before ICV acceptance produced 10 checks, an acceptance failure and no manifest. Other withdrawals stopped start, build or packaging. Negative cases include incomplete and expanded claims, substitution, stale or replayed evidence, unavailable authority and attempts to cross authorization gates. These are synthetic observations only; no owner decision, human identity or grant was verified.