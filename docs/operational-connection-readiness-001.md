<!-- coderabbit-ai-generated:v1 -->

# MAX-FACTORY-OPERATIONAL-CONNECTION-READINESS-001

**PARTIAL — preparation implemented, activation disabled.** This is the current Factory dependency register for one isolated, zero-spend nonproduction trial. It is not an authority ledger. MAX-FACTORY-OPERATIONAL-INTEGRATION-APPROVAL-001 already authorizes preparation of the tracks. Existing [approval history](operational-integration-001-approvals.md) stands. No new owner decision, active assignment, operational scope or deployment is inferred.

## Decision register

Source baselines: Factory e3018aa45ec74c634335abc30dd74029f8d9a750 and Portal 7205d487557dbe105c9640faceef37fdbd2e88aa. Portal paths below are relative to jurreaumax1354/max-portal. MAX-CORE and the registry service were found in this checkout. No separate authoritative checkout or owner-supplied live record was available. The Portal appointment packet at `docs/architecture/audits/MAX-COGNITIVE-RUNTIME-INTEGRATION-003-APPOINTMENT-PACKET.md` records open roles for a related program; neither it nor Git ownership identifies authorized appointees here.

For **each** row supply an independently verifiable decision ID, appointed signer and alternate, authority and acceptance reference, precise service revision and isolated environment ID, allowed operation and exclusions, UTC validity and revocation contact, audit location and retention. Attach records through the owning system, never credentials. Each approval field in the [disabled profile](../config/nonproduction-readiness.json) points to its row's decision. Pending means not evidenced here. No requests were sent.

| ID / responsible owner | Interface and permission requested (nonproduction only) | Open prerequisite and required acceptance evidence | Status / separate operational permission |
| --- | --- | --- | --- |
| B / BEEMAX operator + Portal transport owner | PythonFactoryTransport.exchange → FactoryInbox.submit/read; one named caller and audience, submit/status/result only | Private transport binding and integrity scheme, peer mapping, result store ACL; reject foreign actor, reconcile a lost acknowledgment and retrieve after restart | Pending; yes, caller and per-operation decisions |
| I / ICVS and Kernel operator | icvRegistryApi, projectsApi, handleProjectICV; resolve one active ICV and authorized task, no delegation | Dated registry and permission snapshot, supported task mapping, exact workflow/step/assignment, valid lease, model and result attestation; demonstrate suspension blocks acceptance | Pending; yes, Governor assignment plus executor decision |
| E / Portal environment owner | PROJECT_ICV_EXECUTOR or expressly approved embedded mode, isolated workspace and transport | Select one mode, attest service identity, environment, quotas, network restrictions, zero spend, stop control and teardown; verify denial outside namespace | Pending; yes, environment access and invocation |
| G / Governor and manufacturing authority owner | GrantResolver.resolve + AuthorizationProviderV1.decide; resolve current decision for each protected action | Confirm authoritative provider ID, approved connector and scope translation below; return issuance, denial, expiry, revocation and audit references | Pending; yes, scoped revocable authority distinct from appointments |
| S / MAX-SIM service and Portal environment owners | SimBinding, SimAuthority.authorize, SimReceiptTrust.authentic; one named simulator and simulated lifecycle only | Register destination, issuer, transport, independent verifier key reference, custody/rotation policy and replay store; prove invalidation and signed rejection | Pending; yes, simulation permission only; no AUTH-4 |
| F / Factory service owner + evidence custodian | FactoryInbox, LocalFactory.run, GateBSimVerifier.evaluate; own private endpoint and evidence acceptance | Confirm endpoint audience, append-only audit and receipt linkage, restart/reconciliation store, retention, removal receipt and independent recovery witness | Pending; yes, execution and restricted custody/read access |

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ad4645ee68aa02b3e9748c613915525938ef4d3c7deecffe8a4944bea67893ad -->

## Owner evidence register — ATTESTATION-001

**0/6 verified · operational connection BLOCKED · activation DISABLED.** The [v1 intake contract](owner-attestation-001.md) extends the six rows above. The [machine-readable packet policy](../config/owner-attestations.json) uses stable owner keys. Dependencies below are cross-checks before joint clearance; the six decisions can be prepared independently. Founder track approval stands.

| Owner system / packet | Responsible approver role | State | Outstanding packet evidence | Related owner keys |
| --- | --- | --- | --- | --- |
| [BEEMAX / Portal](owner-approval/beemax.md) | BEEMAX operator and Portal transport owner | REQUEST_PREPARED | caller, transport, integrity, results, withdrawal | portal, factory, governor |
| [ICVS / Kernel](owner-approval/icvs.md) | ICVS and Kernel operator | REQUEST_PREPARED | registry, mapping, assignment, lease, result | portal, governor |
| [Portal execution environment](owner-approval/portal.md) | Portal environment owner | REQUEST_PREPARED | mode, namespace, limits, stop, recovery | icvs, governor, factory |
| [Governor / Manufacturing Authority](owner-approval/governor.md) | Governor and manufacturing authority owner | REQUEST_PREPARED | provider, translation, issuance, withdrawal, delegation | factory, portal, icvs |
| [MAX-SIM / Portal](owner-approval/sim.md) | MAX-SIM service and Portal environment owners | REQUEST_PREPARED | destination, issuer, custody, withdrawal, receipt | governor, factory, portal |
| [Factory evidence custody](owner-approval/factory.md) | Factory service owner and evidence custodian | REQUEST_PREPARED | endpoint, storage, acceptance, recovery, retention | beemax, icvs, portal, governor, sim |

For **each** row: no dispatch receipt, no named approver established, no evidence received, identity/authority/decision/revocation files missing, verification UNVERIFIED, expiry unknown and revocation unknown. No independent verifier or verification timestamp is recorded. No owner response was inferred. Run the [offline register](../tools/owner_attestations.py) with current evidence to derive the next dated assessment. A separate verified operational authorization is mandatory even if every row becomes VERIFIED.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:1b044fc164b3b99616dd43d21cf7f456c212fea5ca045cf8fe1c1cdad6366343 -->

## Custody lifecycle — OWNER-EVIDENCE-INTAKE-AND-VERIFICATION-001

Use the [intake contract and reconciliation runbook](owner-evidence-intake-001.md) and [custody tool](../tools/owner_intake.py) for the six packets above. The offline register distinguishes dispatched_at, received count, accepted count, latest intake result, authenticated decision, technical verification, review completion, verification time, expiry/revocation and currently_valid. Each state transition is tied to a dated audit event, input and review digests and prior head.

At handoff all six are REQUEST_PREPARED: no delivery records, submissions, reviews or rejections. Verified 0/6. No operational clearance. The empty register reconciled on restart. Test-only transitions never enter this register. The operational provider, grants and private connections remain subject to the owner prerequisites below.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:38e1143e10b9e306fbbd0b46536297c1d373427a772eafef0e7e02dc68607a10 -->

## Bridge v1 evidence addendum

[Governor-to-Factory bridge v1](governor-factory-authorization-bridge-001.md) passed offline synthetic checks only. **0/6 verified; no dispatch; operational translation BLOCKED.** These requirements extend the existing rows, not the approval scope.

| Owner key | Required evidence for the same job and environment |
|---|---|
| governor | Approved provider binding, issuer appointment and delegation, exact AUTH-1/2 scope and current withdrawal source. Supply independently pinned redacted allow/deny/withdrawal traces including the result fence. |
| beemax | Private authenticated caller, Factory audience, request fingerprint, challenge integrity, retry and replay records. |
| icvs | Active eligible identity, supported task, workflow/step assignment, expiry, withdrawal and attributable result. |
| portal | Isolated executor namespace, enforceable ceilings, stop timing, teardown and recovery witness. |
| sim | Independent MAX-SIM issuer and destination trust, rotation, receipt custody and invalidation, separate from manufacturing. |
| factory | Durable audit and artifact linkage, independent checkpoint custody, atomic acceptance fence and restart reconciliation. |

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:1298d11d72174724d32a3b7bfbf3cc7dc50363b1e8995c29e156270758345d04 -->

## Atomic acceptance v1

[Local commit and recovery procedure](atomic-authorization-acceptance-001.md). The synthetic guard orders in-process withdrawal with result persistence. It is not a Governor epoch. Keep operational acceptance **BLOCKED** and all six packet states unchanged.

- Governor / manufacturing authority and Factory custody: supply the conditional commit mechanism, enforceable deadline and durable allow/withdrawal/uncertainty receipts. Independently retain the decision, transaction, audit prefix and final checkpoint, result and manifest digests. Demonstrate recovery after loss of the commit response.
- ICVS and Portal execution: bind the active assignment lease to that same commit and prove isolation, stop and teardown under withdrawal.
- BEEMAX / Portal: pin authenticated correlation and reject replay or incomplete readback after restart. MAX-SIM / Portal: require independently reconciled Gate A and destination trust; never promote a simulated outcome to external authorization.

## Source-to-connection map

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f722a4817fe81b1b6b9b758128c3f55eca6d0084926836a04d859a075eec9c73 -->

### Authority

[Governor verification and operator checks](governor-authority-verification-001.md) — **PARTIAL**. Offline SQL tests verify Portal product/session enforcement. The Python job decision binding and result-acceptance fence remain unverified. Keep activation blocked pending owner evidence.

<!-- /coderabbit-ai-generated:v1 -->

1. Portal `apps/worker/src/routes/staff-auth.ts` staffAuthApi issues staff sessions. `apps/worker/src/access.ts` staffIdentity accepts configured opaque credentials or verified bearer JWTs; `apps/worker/src/staff-jwt.ts` verifyStaffJwt checks session state. A session ID is a reference, not a credential. Production project start requires the requesting Governor's live session. The BEEMAX service identity must not inherit the human Governor session.
2. `apps/worker/src/routes/projects.ts` projectsApi handles POST /api/projects/{id}/start and /factory-handoff with idempotency checks. The latter targets Portal ProductFactoryActor, not Python. `apps/worker/src/operations.ts` and the handoff use `apps/worker/src/factory-authority.ts` factoryGrant. The product origin and optional decision markers in security_audit bind actor and staff_sessions. factoryAuthorized checks configured Governor and current expiry/revocation. factoryFence guards writes in `apps/worker/src/execution.ts` and `apps/worker/src/factory.ts`. Do not use the unbound fixture exception as an operational connector.
3. This proves Portal product authority in source. It does **not** establish the authoritative issuer for arbitrary Python manufacturing actions. No approved binding from that issuer to [GrantResolver](../src/factory/runtime/bemax_interop.py) was evidenced. Require G to resolve the request fingerprint and exact job against that provider, pin its ID independently and obtain a fresh [ProviderDecision](../src/factory/runtime/authorization.py) for job_id, project_id, principal, executor, action and canonical workspace resource. Bind product/version, tier, repository/revision, environment, tenant, permitted action set, limits and assignment to the same independently approved scope. These are not all fields of AuthorizationRequest. Deny any lossy translation. Never convert a Portal product Boolean into an action grant.
4. check_provider rejects mismatched requests, untrusted issuer, missing references, nonlocal or spending authority, inactive/revoked decisions and invalid UTC windows. Preserve its local-only and zero-spend checks. [LocalFactory](../src/factory/runtime/local.py) uses synthetic job IDs and built-in stage principals. A later trial must use compatible local execution or obtain explicit interface review; do not relabel remote execution as local. No service connector or registry was introduced.

### ICV capability and assignment

Portal `apps/worker/src/routes/icv-registry.ts` icvRegistryApi exposes Governor-only /api/registry/icvs. `services/icv-registry/transitions.ts` tracks administrative and assignment transitions. `apps/worker/d1/runtime-icv-seed.sql` is an insert-if-absent seed, not live status. All four seeds declare read access, supervisor bemax. **Zero owner-confirmed manufacturing mappings were evidenced; live counts unknown.**

| Candidate | Declaration / seed | Possible review input only; operational eligibility |
| --- | --- | --- |
| research-icv | research / active seed | Research source evidence via separate path; no build, archive inspection or release authority |
| analysis-icv | analysis / inactive seed | Requirements analysis draft; not assigned |
| writer-icv | writing / inactive seed | Handoff text draft; not assigned |
| review-icv | review / inactive seed | Review observations; cannot decide Gate A or verify receipts by role |

`max-core/identity/IdentityEngine.ts` creates and validates identity objects; `max-core/registry/ICVRegistryImpl.ts` registers lifecycle handlers in process. Neither supplies an approved Portal assignment. `apps/worker/src/research-authority.ts` authorityEvent and sessionFence cover research execution specifically. Do not extend that grant.

projectsApi creates workflow/step identities; `apps/worker/d1/migrations/0034_project_orchestration.sql` orchestration_step_claimed associates actor, workflow and ICV. `apps/worker/src/project-orchestration.ts` processProject journals inputs and uses a lease; non-research calls use PROJECT_ICV_EXECUTOR.fetch at the private project-icv.internal/execute boundary. `apps/worker/src/embedded-project-icv.ts` withEmbeddedProjectICV preserves an explicit binding; otherwise both enabled flags and provider/model/budget checks are required. `wrangler.toml` flags do not establish approval. `wrangler.project-icv.toml` describes a production target. Neither mode is approved here.

`apps/worker/src/project-icv-gateway.ts` handleProjectICV checks the identity/capability pair, assignment, running project and lease. Its result fence checks session, active capability and lease; lost execution certainty can yield uncertain/409. This is not proof of immediate process cancellation. Return projectId, workflowId, stepId, assignmentId, icvId, provider/model and reviewed inputs linked to the operation and authenticated result digest. [Draft correlation](../src/factory/runtime/portal_icv.py) does not attest manufacturing. The [synthetic inspector](../src/factory/runtime/icv_inspection.py) explicitly pins synthetic identity and environment. No declared gateway target implements archive-inventory. I and G must identify a genuinely supported task or authorize a separate extension before integration. Recheck identity, grant, assignment and lease at dispatch and acceptance.

### BEEMAX transport and custody

Portal `apps/worker/src/bemax/runtime/engine.ts` BemaxRuntime.process handles reasoning. `apps/worker/src/bemax/tools/executor.ts` ToolExecutor checks ownership and required approval. `apps/worker/src/bemax/tools/python-factory.ts` pythonFactoryTools uses an injected exchange; tool context actorId alone is not peer authentication. Preserve [v1](beemax-factory-interoperability-001.md): host authenticates both services through an owner-approved private channel, pins environment, audience and endpoint, derives peer independent of payload and binds it to bemax_id. Require integrity over method, exact request fingerprint, request/correlation IDs, freshness, idempotency key and response. Reject wrong actor, altered fields and unsolicited assignments. V1 accepts no caller ICV assignments; the host must resolve them independently.

Persist accepted request, fingerprint, peer, idempotency and replay keys atomically with job ID before acknowledgment. Poll status and result with job and correlation under fresh decisions. Preserve stage events, terminal failure reason and separate gate evidence. No assumed push channel. Default adapter exchange timeout is 3 seconds. On timeout mark unknown, query by known identity, reconcile owner-held request mapping if job ID was lost and never blindly redispatch. A duplicate must return the same job; changed fingerprint or conflicting keys must fail. Current inbox state is process-local: after restart an existing directory can prevent a duplicate without enabling readback. B/F must prove durable recovery before use.

### MAX-SIM and evidence custody

Portal `apps/worker/src/max-sim-distribution.ts` simulateDistribution consumes SimBinding and SimAuthority.authorize and replays MAX-CORE events. `scripts/max-sim-distribution-fixture.mjs` signs only test output. No approved nonproduction issuer, trust registration service, rotation evidence or private route was found. Neither the local test key nor a key returned with a submission may establish trust.

S must supply independently authenticated registry evidence pinning environment SIMULATED, destination, issuer, Factory audience, allowed target/profile, policy revision, key ID/fingerprint, algorithm, validity and revocation source. Keep the private key under destination custody, separate from Factory and transport credentials. Require mutually authenticated private ingestion and receipt return. Preserve signed original bytes and detached signature. V1 does not carry a key ID: resolve it from the independently trusted binding for the attempt, outside the payload. Rotate by registering and independently verifying the successor before cutover; pin one key per attempt. Stop on ambiguous key, stale status, compromise or revocation; quarantine affected receipts and require reassessment. Retain old public verification metadata for history, never as new authority.

[GateBSimVerifier](../src/factory/runtime/sim_distribution.py) verifies signature via SimReceiptTrust, exact scope, package, manifest, challenge, issuer, policy, freshness and event order against [destination policy](../src/factory/runtime/destination_verification.py). Persist challenge consumption and event IDs atomically across restarts. Rejection, acceptance without publication, publication and rollback remain distinct. Gate B-EXT stays blocked. No real distribution action is proposed.

F must link original request and authenticated actor → grant decision IDs, evidence references and UTC windows → job, assignment, lease and operation → ordered events and denials → audit/report digest, Gate A manifest and artifact → challenge, signed receipt, verification policy/key version and SIM decision → exact readback. Persist before releasing results. Require append-only custody, tenant isolation, scoped readers, retention/deletion policy, independent witness and recovery from an immutable snapshot. Record evidence-access decisions and unknown outcomes. Exclude credentials. Local JSONL, inbox dictionaries, single-use verifier memory and `max-core/provenance/ProvenanceRecorder.ts` in-memory replay alone are insufficient.

## Disabled review procedure

[Review tool](../tools/connection_readiness.py) is separate from the runtime configuration. Its FIXED and FIELDS definitions are the strict v1 schema. All six groups use nullable opaque references, including approval IDs. Use a disposable profile copy outside source control, with separate owner evidence; no endpoints are resolved. Keep enabled=false, environment=nonproduction, max_spend_usd=0 and external_distribution=false. The Governor action names one proposed operation; check each operation individually. The caller audience must match the Factory endpoint. No enable flag or automatic fallback exists.

~~~sh
PYTHONPATH=src python3 -m tools.connection_readiness
PYTHONPATH=src python3 -m unittest discover -s tests -p test_connection_readiness.py -v
~~~

Default exit 1 lists missing inputs. For a later **offline** comparison supply --profile and --observation with separate JSON files. Observation.observed has the same disabled shape populated from independently reviewed evidence. Sibling booleans authenticated, identity_active, assignment_running, transport_ok, readback_ok and custody_complete must be true; isolated (emergency stop), grant_revoked and key_revoked must be false. grant_expires_at and lease_expires_at must be future UTC ISO timestamps. Missing or mismatched data blocks review; malformed input exits 2. A zero exit means only that references agree. The tool cannot authenticate evidence, issue a decision or authorize connection. [Tests](../tests/test_connection_readiness.py) exercise offline diagnostics, not actual outages or live revocation.

## Later acceptance and isolation runbook

1. Before a separate activation package, collect B/I/E/G/S/F records, verify appointments independently, reconcile revisions and exclusions and resolve the scope and task gaps above. Confirm a disposable namespace, budget and compute/time/storage bounds, stop contacts, custody targets and teardown. Keep the present profile disabled.
2. Under separate authorization first test wrong peer/audience, stale decision, out-of-scope job and unavailable provider; require correlated denials with no workspace mutation. Verify owner-approved identity and lease, exercise revocation before dispatch and in flight, and reject late output. Require stop evidence from the executor, not merely a missing result.
3. Only with current grants run one approved synthetic objective. Reconcile all evidence and verify negative receipt, stale key, cross-job, replay after restart, duplicate request, timeout, denied read and unavailable custody. Verify a lost acknowledgment cannot create a second job. An independent witness must recover the same results and hashes before promotion.
4. On compromise, expiry, custody loss or ambiguous state: B/F freeze affected intake, dispatch and result release; E isolates the namespace and stops workers; I withdraws the assignment; G revokes authority; S suspends affected signing trust. Reject new or late effects and preserve restricted evidence. If scope is uncertain, isolate all dependent work. Only independently authorized, unaffected jobs may continue. Do not auto-retry.
5. Reconcile outstanding requests, receipts and external effects against owner logs. Require fresh decisions, repaired trust and witness sign-off before any separately authorized restart. End the trial with access removal, resource teardown and retained custody receipts.

## Maturity at handoff

| Boundary | Evidence | Operational state |
| --- | --- | --- |
| Five-tier local chain | [Accepted execution](full-chain-qualification-001.md): 119 tests and five signed local simulations, reused unchanged | Locally qualified only |
| Owner packet and disabled configuration | Eight offline tests passed; default review blocked as intended | Prepared, not activated |
| Provider, authentic ICV, private caller, SIM trust, custody and isolation | Source and prerequisites above; no owner-backed trial | BLOCKED |
| External distribution | Separate destination and AUTH-4 required | Excluded |
