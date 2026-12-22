<!-- coderabbit-ai-generated:v1 -->

# MAX-SIM Factory distribution — execution report

**Overall: PARTIAL.** The five actual Factory release fixtures passed the
local SIM distribution path. The operational authorization provider,
environment approval, durable receipt custody and external distribution
remain unverified.

## Repository and capability boundary

The connected Factory repository started at
`51fcbd772964c4d34e67e7a833536c07f4484516`. The accessible MAX-SIM source
was the Portal-hosted implementation at `ce6db3fe13bb40dea03a7717b33733520214f553`.
No standalone MAX-SIM checkout or authorized connection was supplied. A
read-only check of the obvious GitHub owner/name candidate returned HTTP
404, which does not rule out an inaccessible or differently named repository.

The [Portal scenario reader](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/apps/worker/src/max-sim.ts)
loads recorded sports scenarios behind the staff boundary. The
[product blueprint](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/docs/engineering/MAX_SIM_PRODUCT_BLUEPRINT.md)
describes governed, replayable models; the existing
[MAX-CORE engine](https://github.com/jurreaumax1354/max-portal/blob/ce6db3fe13bb40dea03a7717b33733520214f553/max-core/simulation/engine.ts)
provides guarded transitions and replay. No compatible distribution ingestion
or authenticated receipt interface was found in the inspected MAX-SIM /
Portal / MAX-BRIDGE material. The Portal extension runs as a new model on
MAX-CORE and adds no route, migration, production binding or public interface.

## Trust and evidence flow

1. The Factory derives the exact product, job, version and target from its
   manifest, verifies all packaged file digests and pins a fresh attempt
   challenge. It passes package bytes and the original manifest to MAX-SIM.
2. The simulation model checks the destination registration, release scope,
   manifest hash, required file set, file hashes and authorization callback.
   The local callback accepts only the scoped, expiring, zero-spend test
   request. It does not stand in for operational MAX authorization.
3. The model uses MAX-CORE to record validation, submission and acceptance or
   rejection. Publication requires a separate modeled transition. A rollback
   is a new linked event, not a rewrite. Recovery uses a new scoped attempt.
4. A separate Node process signs the exact receipt bytes using a transient
   Ed25519 fixture key. Factory verification uses the pinned public key
   only. The receipt binds issuer, environment, Factory identity, job,
   product, release/build/target/profile, manifest and artifact digests,
   attempt challenge, submission and event IDs, observation and expiry, and
   provenance. Scoped acceptance/publish/rollback are simulated outcomes,
   not statements about an external destination.
5. The [SIM adapter](../src/factory/runtime/sim_distribution.py) verifies
   receipt provenance and package bytes, then uses the
   [existing Gate B verifier](../src/factory/runtime/destination_verification.py)
   to validate ordered history and exact required outcome. An accepted-only
   receipt blocks a publication-required Gate B-SIM; explicit rejection,
   publication failure or rollback fails it. Invalid, untrusted, stale or
   missing evidence blocks it. Same-attempt duplicate consumption and
   cross-attempt replay are denied. Operational durable custody and
   cross-host authorizations remain the responsibility of existing owners.

The local fixture key is **test-only**. The evidence bundle includes its
public key and detached signatures; the private key is discarded. This
demonstrates separate local signing and verification, not a MAX office,
operator or production trust identity. No external credential was acquired.

## Five-tier results

| Tier | Original artifact | Local Gate B-SIM | Gate B-EXT |
| --- | --- | --- | --- |
| T1 Queue Planner | `queue-planner.pyz` | PASSED · simulated publication | BLOCKED |
| T2 Progress Quest | `progress-quest.pyz` | PASSED · simulated publication | BLOCKED |
| T3 Orbital Survey | `scene.pyz` | PASSED · simulated publication | BLOCKED |
| T4 Session Sync | `session-sync.pyz` | PASSED · simulated publication | BLOCKED |
| T5 Immersive Replay | `immersive-replay.pyz` | PASSED · simulated publication | BLOCKED |

All five original artifacts target local Python. A separate target fixture
exercises configured target eligibility without claiming platform exports.
MAX-SIM validates package membership, identity and bytes and does not
execute artifacts. The receipt bundle contains each original job ID,
manifest/artifact digest, simulated event and signature.

## Qualification and remaining dependencies

The [Factory integration tests](../tests/test_sim_distribution.py) cover
malformed or missing manifests and packages, modified bytes, wrong identity,
version or target, invalid signature and issuer, stale and replayed
receipts, duplicate consumption, timeout, revoked or unavailable approval
through the existing Factory boundary, and distinct failure/rollback outcomes.
The local execution additionally evaluated all five original manifests.
Reproduce with the [exercise tool](../tools/sim_distribution_exercise.py)
using the compiled Portal model, its local fixture runner and the prior
five-tier qualification record.

| Dependency | Responsible owner and next evidence |
| --- | --- |
| Operational MAX-SIM transport | MAX-SIM and Portal environment owners must name the approved isolated execution and receipt return interfaces, destination ID and authoritative receipt verifier/key custody. No route or external binding was activated. |
| Operational authorization | Authorized MAX Governor / manufacturing authority and environment owners must supply existing job/executor/action/workspace grant and expiry/revocation procedure. Keep simulation and actual distribution grants separate. |
| Gate B-EXT | Founder selects an external destination and required outcome; destination owner approves its interface and verifiable exact artifact outcome; authorized issuer supplies any applicable AUTH-4. See the [approval register](operational-integration-001-approvals.md). |

No external destination contact, public release, store submission, paid
infrastructure, credential acquisition, migration, push, merge or deployment.
