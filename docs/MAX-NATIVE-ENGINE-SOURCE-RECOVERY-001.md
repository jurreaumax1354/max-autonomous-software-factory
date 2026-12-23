<!-- coderabbit-ai-generated:v1 -->

# MAX-NATIVE-ENGINE-SOURCE-RECOVERY-001

**PARTIAL • 23 December 2026.** The shortest authentic reference path is the MAX-GAMES Proof World model in Portal, not a generated Android or Swift counter. A second, richer game is MAX-CHESS. Neither is a verified portable source distribution. No authentic five-target build, launch, human playability or distribution is established.

## Independent findings

| Track | Verdict | Scope |
| --- | --- | --- |
| WS01 | PARTIAL | Three repositories; Portal remote history and bundles extend the shallow workspace. Original engine ownership records incomplete. |
| WS02 | PARTIAL | Chess has real rendering paths; separate sports frame probe passed. Shared renderer/export ABI unverified. |
| WS03 | PARTIAL | Proof-world grid dynamics and clock executed. General physics and portable simulation handoff unverified. |
| WS04 | BLOCKED | Product-specific launch and state code recovered. No MGR launcher or MAX PLAY installation contract. |
| WS05 | PARTIAL | Proof World and MAX-CHESS source recovered; neither supplies an independent native project manifest. |
| WS06 | BLOCKED | Factory destination adapters exist. No authenticated native exporter input for any of the five. |
| WS07 | PARTIAL | Reproduced Web and PWA rejection. No approved MAX-BRIDGE delivery binding. |
| WS08 | PASS | Shared computation, event, storage and lifecycle interfaces located; local model execution verified. |
| WS09 | BLOCKED | Readiness inventory refreshed; both native worker environments absent. |
| WS10 | PARTIAL | Integration seams traced. Synthetic branches retained; authentic end-to-end manufacture blocked. |
| WS11 | BLOCKED | No original MAX-AF packets attributable to current commits. |
| WS12 | PARTIAL | Branch-local MII graph tested. Factory worker delegation, cancellation and distributed commit unverified. |

## WS01 · Source map and custody

Baseline and starting HEAD: `5a7c27b0a7499a9c6fc2c158993c360e2da827a3`, clean, jurreaumax1354/max-autonomous-software-factory, branch `coderabbit/create-private-factory-repository/406cf6be`. Linear parent chain oldest first:

- 7b8a588f477877bd6c0bb04fc233fd1dfd54651f — consolidated export.
- d5996c521ff6943a9009981ca496d6020c9da9f6 — parallel construction, an intervening commit, not a divergent baseline.
- 932cc85614508443af0c0ef560a8e8b5287ca7ca — bounded common-source projections.
- 5a7c27b0a7499a9c6fc2c158993c360e2da827a3 — native-worker assessment.

Only this report changes Factory. Resolve its introducing commit with `git log -1 --diff-filter=A --format=%H -- docs/MAX-NATIVE-ENGINE-SOURCE-RECOVERY-001.md`. The accompanying native-engine-recovery.json records that resulting SHA and post-commit tree status outside the self-referential Git object. Its repository appendix lists scanned refs, commit sets, bundle heads and SHA-256 pins; history scanning means path, message and targeted diff searches, not a line review of every revision.

- **P** = jurreaumax1354/max-portal, clean local/beemax-factory-interoperability-001 at 7205d487557dbe105c9640faceef37fdbd2e88aa. Local shallow lineage ce6db3fe13bb40dea03a7717b33733520214f553 (main) → fb7f92d2424a78ff6258f68df0db9397b02c41a5 (local/max-sim-factory-distribution-001) → c92bd4e33bb9bdc0423660a2ed5c3e90d6ee3624 → local HEAD. Distribution fixture is local work.
- Separate Portal bare inspection: main ce6db3fe13bb40dea03a7717b33733520214f553, 41 heads, 556 reachable commits. **M** = coderabbit/marketplace-commerce-instantiation/cf4d5e60 at fbfe459d5741ca6438daa72f6dbee79652bea38f. Never assume M is integrated into P. No Factory or Portal tags located. All 13 tracked Portal Git bundles unpacked in temporary storage, including chess acceptance, remediation, rebase, cognitive, Marketplace and Portal repairs. Ten unique additional commits; no original MAX-AF texts identified. No merge or recovery into the live checkout.
- **Planetary** = jurreaumax1354/plnanetary-max main ed19a0654ef474778a315d95a2d603e45b1a7088, referenced in P docs/architecture/MAX-REPOSITORY-OWNERSHIP-ADR.md (proposed). cognitive/sim_compute.py:165 returns pending for scenario simulation; maxos_bridge/universe.py provides optional MAX-OS-1 linkage with local fallback, not a platform delivery bridge.
- Searched reachable history and source for identifiers, filenames, camel-case interfaces, registry references, tests and engine roles. Prior Games, MII and chess task IDs in JSON are leads, not authenticated source. No organization-wide visibility claim. Separate authoritative engine repositories and named custodians remain unconfirmed.

## Technology inventory

Classification is scoped to the named implementation below. NOT_FOUND means absent from inspected evidence only. A registration is not execution.

| Technology | Classification | Basis |
| --- | --- | --- |
| MAX RENDER | IMPLEMENTED_UNQUALIFIED | Chess RenderDesk + visuals/renderer.ts; shared camera/scene contract still in MII architectureGaps. |
| MAX PHYSICS ENGINE | IMPLEMENTED_EXECUTABLE | Only the discrete gridPhysics implementation of MaxPhysicsEngine. MII route names this exact check. |
| MVE | NOT_FOUND | No attributable implementation, schema or compiler found. |
| MAX-SIM | IMPLEMENTED_EXECUTABLE | Local simulation and distribution model; no live trust inferred. |
| MGR | NOT_FOUND | No MAX Game Runtime loader or runtime package identified. |
| MAX-ANIMATION | NOT_FOUND | Chess moveAnimation.ts is product code, not an attributable common subsystem. |
| MAX-MOTION | NOT_FOUND | Sports pose inputs and chess transforms do not identify an owned motion API. |
| MAX-CORE | IMPLEMENTED_EXECUTABLE | TypeScript 0.2.0 simulation and world transitions. |
| MAX PLAY | NOT_FOUND | No player-facing install, access or update service established. |
| MAX GAME DISTRIBUTION | NOT_FOUND | No named implementation; proposed Games Lane releases and simulation are distinct. |
| MAX-native project/source format | NOT_RECOVERED | Runtime state and PGN are not build inputs for a universal native loader. |
| MAX-native exporters and compilers | NOT_FOUND | No recovered native project → platform builder. Factory native-capability/v1 is discovery only. |
| MAX-BRIDGE | INTERFACE_ONLY | Factory-side adapter requirements and handoff candidates only. |
| MII | IMPLEMENTED_EXECUTABLE | Portal feature branch graph only; no approved Factory dispatch inferred. |

## WS02–05 · What is actually created and executed

**Proof World** (P, introduced by 8b582a629674f5d74acd997827c5c40fd4672bec). Source is TypeScript, not an engine asset bundle. `max-core/world/proof.ts` defines ProofWorld modelVersion 1, id/name/hour, player position and velocity, resident memory and bounded event tail. createProofWorld starts at hour 8. applyWorldAction consumes a discriminated action, returns a new state, and leaves elapsed-time entry to its host. No portable dependency graph, scene serialization, content rights or project loader follows from this state.

- WS03 corrects the previous PLANNED assessment. MaxPhysicsEngine.tick takes integer position and unit cardinal velocity at Δt=1. gridPhysics adds the vector; movement outside 0–6 or into (3,3) preserves position and zeros velocity. No rigid bodies, continuous integration or general collision solver inferred. M apps/worker/src/routes/mii.ts:63 explicitly exercises this implementation as MAX-PHYSICS.
- Physics handles movement. MaxSimEngine.advance delegates one clock step to SimulationEngine using proof-world-clock 1.0.0. Preserve model version, starting state, ordered inputs, clock and transition receipts for replay. Keep host elapsed time explicit. P apps/worker/src/max-sim.ts builds sports scenario trees; it does not integrate forces.
- P apps/pages/src/pages/MaxGames.tsx → components under apps/pages/src/components/proof-world/ (ProofWorldPanel.tsx and WorldScene.tsx). Three.js WebGL, hour-dependent background, hemisphere lighting, perspective camera, mesh geometry and standard materials consume state. apps/worker/src/proof-worlds.ts proofWorldsApi stores owner-scoped state_json with request-key idempotency, versioned writes, conflict handling and capped 168-hour catch-up. See openapi/schemas/proof-worlds.yaml, apps/worker/test/proof-worlds.test.ts and tests/playwright/proof-world.spec.ts. Only pure state transitions exercised here, not DB persistence or browser rendering.

**MAX-CHESS** (P, including d58e5d9e2bba5353543cfa973115b31d0554a14f). apps/marketplace/package.json identifies @max/marketplace 0.1.0, TypeScript/Vite, React 19, chess.js 1.4 and Three 0.187 ranges. Under apps/marketplace/src/chess/, MaxChess.tsx loads PGN and coordinates study, moves and replay. practice.worker.ts, replayArchive.ts and spatialContract.ts are specific to chess. max-chess/1/position carries FEN, selection, replay and last move; decodePosition checks sequence and reconstructs legality. PGN/FEN describe games and positions, not build projects.

- RenderDesk.tsx and BattleTimeline.tsx expose MAX RENDER views. ChessScene.tsx handles camera/input picking. visuals/boardStage.ts, materials.ts and pieceModels.ts specialize scene assets. visuals/renderer.ts createBoardRenderer provides resize, draw, invalidate, nativeContextRestored and dispose around WebGL or softwareBoard.ts. That lifecycle is a reuse candidate; isolate board coordinates, piece semantics and moves first. visuals/moveAnimation.ts interpolates adjacent authoritative moves with easing/lift and capture scaling; it is not evidence of a general motion or animation engine.
- Independent P tools/sports/render.cpp probe: synthetic coordinates → orthographic articulated ellipsoids → 288 raw RGB frames, 640×360. scripts/sports-film/render.cpp is another product renderer. No universal MAX RENDER identity inferred. See P docs/architecture/max-shared-engine-architecture.md and M icvs/mii.ts architectureGaps.
- WS04: browser products have distinct initialization, actions and state handling. No verified MGR installation, game loading, audio, save migration, player access, update or native diagnostics contract. Require runtime owner traces per package/device for install → launch → initialization → render → input → persisted state → diagnostic/recovery → update. Human assessment remains separate. No MAX PLAY or mobile/desktop runtime was exercised.

## WS06–07 · Exports and platform integration

All verdicts in this table apply to authentic native source. No native package or signature was generated.

| Destination | Native path | Required interface and qualification |
| --- | --- | --- |
| Google Play AAB | BLOCKED | Android owner: export application ID/version, manifest, resources and compatible source; tools/android_production.py → product.aab. Require base DEX/resources.pb, BundleConfig.pb and bundletool inspection. |
| Android Direct APK | BLOCKED | Android owner: distinct Direct manifest, SDK/permissions and assets → product.apk. Verify classes.dex, resources.arsc, badging, alignment, signature then install/upgrade on authorized devices. |
| Apple iOS | BLOCKED | Apple owner: compatible UIKit entry, bundle ID/version, assets, entitlements and privacy inventory → tools/ios_production.py unsigned Fixture.xcarchive.zip. Check app structure before separately approved export. |
| Web | BLOCKED | Runtime owner: browser loader and digest-pinned resources → tools/web_production.py restricted site.zip. Check startup, interaction and dependencies independently. |
| PWA | BLOCKED | Runtime owner: separate web+pwa branch and site.zip. Require secure context, icons, manifest, worker, offline shell and update recovery; independent installation evidence. |

**Contract mismatch.** [Factory handoff](../tools/programme.py) _handoff creates only a candidate. It uses execution_sha256 as build ID and the target as destination. P scripts/max-sim-distribution-fixture.mjs instead binds max-sim:local-distribution, local-v1 and local-python/local-desktop. P apps/worker/src/max-sim-distribution.ts simulateDistribution requires:

1. Exact scope, factory, distinct issuer, allowed platform, profile, a 48-hex challenge, SHA-256 and bounded identifiers. The plus in web+pwa fails the ID grammar.
2. Exact manifest keys job, project, scaffold, sha256, target, version. project must equal product_id; build_id must equal package_sha256. Point Counter uses product=point-counter, project=programme, additional inventory, source, plan, synthetic and recipe/adapter fields. The site.zip digest differs from the execution digest.
3. Exactly the named artifact, source/__main__.py, source/about.txt and HANDOFF.txt, checked against bounded bytes. Both site.zip inventories have only one outer artifact. The model checks authority **after** these checks. The local fixture signs simulated outcomes only. [GateBSimVerifier](../src/factory/runtime/sim_distribution.py) independently checks trust, package, project, challenge, freshness, scope, lifecycle and replay.

Probe sim11b used isolated test bindings to separate failures: original Web shape rejected; PWA scope rejected; with a diagnostic safe identifier the original PWA shape still failed; exact-key synthetic controls retaining only site.zip failed package completeness for both. Zero authority calls. No validation changes. A prior positive Python fixture does not establish Web compatibility.

**Bounded next contract, not an existing API:** MAX-BRIDGE and MAX-SIM owners must agree a distinct versioned Web/PWA simulation profile. Preserve original signed bytes and bind both product and originating project, execution and package digests, exact branch and an explicit profile ID mapping. Validate ZIP entries against inventory and distinct PWA requirements; require a fresh challenge, applicable authorization, destination receipt and corresponding independent verifier tests. Never add dummy Python files or reinterpret existing receipts. Real delivery needs separate AUTH-4 and destination acceptance.

## WS08–10 · Reuse and worker readiness

P max-core/package.json, max-core/simulation/engine.ts (SimulationModel, SimulationEngine.advanceOnce and verifyReplay), events/index.ts Event, runtime/index.ts Services/ProcessManager/Scheduler/Kernel, runtime/KernelRuntimeManager.ts and storage/index.ts MemoryStorage, SyncStorage and mergeRecords are the shared foundation. History: 4aeb066, 0caf6af. Reuse logical steps and record reconciliation; in-memory history is not a durable game save or worker journal. P max-core/docs/RuntimeSlice.md excludes scheduler job recovery. Local transition replay previously passed; event dispatch and storage sync not requalified.

Fresh [worker probe](../tools/native_workers.py): native-worker-readiness/v1 on Ubuntu 26.04.1 Linux x86_64. See native-workers-recovery.json. Both approvals NOT VERIFIED. Android environment owner: JDK 17, SDK platform 35, build tools 35.0.0, android.jar, AAPT2, D8, zipalign, bundletool.jar missing. Gradle missing but not required by the direct recipe. No adb, emulator or /dev/kvm. Apple environment owner: no approved macOS, stable Xcode build, xcodebuild, xcrun, iPhoneOS SDK, Swift, Apple Clang, actool, codesign or simulator evidence. Verify release channel and deployment floor 16.0; no RC inference. Physical devices unverified. Require pinned images, dependency/license inventory, repeated build comparisons and independent inspection. No provisioning.

### Dependency graph and smallest implementation

1. MAX-GAMES + engine custodians → authorize a pinned Proof World source slice and asset/dependency manifest. Separate pure model from Portal storage, user/session and view. Prove equivalent actions and replay on a standalone host before naming any native source format.
2. Engine/runtime owners → supply source schema, version compatibility, resource addressing, backend entry points, transform provenance and golden render/state fixtures. [native-capability/v1](../src/factory/runtime/native_capability.py) matches a pinned descriptor for manufacture/runtime/export, always executable=false. Do not treat [common-source projections](../src/factory/runtime/common_source.py) as engine compilers.
3. Factory → U01 product_intake.py and source_snapshot.py → U02 execution_plan.py and engines.py (under src/factory/runtime) → independent U03 Web/PWA, U04 Android and U05 Apple recipes with the above workers → U06 [universal checks](../src/factory/quality/universal.py) and [runtime evidence](../src/factory/quality/programme.py) → U07 [consolidated-export/v1](../tools/consolidated_export.py). Reconcile each accepted result, not a sibling verdict. External engines remain optional.
4. MAX-BRIDGE → governed handoff only after package qualification and explicit destination authority → applicable runtime → independently observed interaction and playability. Manufacturing, integrity, qualification, launch, input, playability and authorization each lack authentic five-target evidence.

## WS11 · Historical crosswalk

P docs/architecture/max-games-production-pipeline.md explicitly proposes a Games Lane process. It is not an original Factory submission. Factory 472df2e (foundation), 3317a96 (discovery), 7694e02 (blueprint), U01–U07 and subsequent integration are recoverable under different identifiers. MAX-GAMES and MAX-APPS are customers, not owners of the independent Factory. Preserve current work; no supersession by inference. [Earlier crosswalk](MAX-APP-GAMES-ARCHITECTURE-TRACEABILITY-001.md) still requires dated packets and source/acceptance references from programme records.

| Original | Recovery | Attribution |
| --- | --- | --- |
| MAX-AF-001 | NOT_RECOVERED | Original brief, implementation attribution, supersession and acceptance unresolved. |
| MAX-AF-002 | NOT_RECOVERED | Original brief, implementation attribution, supersession and acceptance unresolved. |
| MAX-AF-003 | NOT_RECOVERED | Original brief, implementation attribution, supersession and acceptance unresolved. |
| MAX-AF-004 | NOT_RECOVERED | Original brief, implementation attribution, supersession and acceptance unresolved. |
| MAX-AF-005 | NOT_RECOVERED | Original brief, implementation attribution, supersession and acceptance unresolved. |
| MAX-AF-006 | NOT_RECOVERED | Original brief, implementation attribution, supersession and acceptance unresolved. |
| MAX-AF-007 | NOT_RECOVERED | Original brief, implementation attribution, supersession and acceptance unresolved. |
| MAX-AF-008 | NOT_RECOVERED | Original brief, implementation attribution, supersession and acceptance unresolved. |
| MAX-AF-009 | NOT_RECOVERED | Original brief, implementation attribution, supersession and acceptance unresolved. |
| MAX-AF-010 | NOT_RECOVERED | Original brief, implementation attribution, supersession and acceptance unresolved. |

## WS12 · Governance and coordination

**Correction to the [earlier local search](u03-mii-factory-contract.md):** M contains real MII source. icvs/mii.ts resolves targets; icvs/mii-execution.ts namedGraph and executeMiiGraph order dependencies, admit up to four callbacks, reuse existing results and stop admitting work after failure. Edges order completion; the caller decides whether prerequisites permit action. No hard cancellation of active work demonstrated. icvs/mii-snapshots.ts defines mii.snapshot.v1. apps/worker/src/mii-lifecycle.ts MiiLifecycle.checkpoints/execute reads actor-scoped access_audit rows, favors successful checkpoints, retains named observations and resumes other passed steps under a write fence. See apps/worker/src/routes/mii.ts, tests/unit/mii-execution.spec.ts and tests/integration/mii-snapshots.spec.ts. Graph tested; database writes, registered instantiation, cancellation, restart semantics across Factory workers and deployment not tested.

MII owner must confirm a supported revision, environment isolation, job/worker binding, lease termination, checkpoint custody and teardown. Keep local coordination until then. Governor and execution owners must authenticate caller, assignment, job, target, resource limits and expiry; refresh through [check_provider](../src/factory/runtime/authorization.py). [accept and reconcile](../src/factory/runtime/acceptance.py) fence local generation, validate outputs and commit acceptance before manifest projection. Local transactional qualification retained. Distributed freshness PARTIAL: revocation after remote check but before durable commit requires Governor/evidence-custody conditional commit or authoritative acceptance receipt. Reject uncertainty. AUTH-0 readiness, AUTH-1 manufacture, AUTH-2 autonomy, AUTH-3 resources and AUTH-4 distribution stay distinct; Gate A and Gate B-SIM cannot authorize Gate B-EXT.

## Evidence index

Machine appendix: outputs/native-engine-recovery.json. Commands are historical local probes run from the Factory checkout; temporary prior-run paths are not portable. Portal TypeScript used Node 24.21 with source import resolution; M loaded directly from pinned Git objects. Six bounded checks completed: Proof World, MII graph, sports renderer (g++ 15 C++17), Web/PWA negative contract checks, worker reassessment and device inventory. First test harness looked up pwa instead of web+pwa; corrected and passed. No change to imported code. No full Portal suite, browser or chess build: installed Marketplace dependencies/Vitest unavailable. No native build, installation, signing or human gameplay tests. Prior 117 Factory passes plus five worker checks retained, not rerun; two actual worker tests still blocked. [Prior evidence and test scope](MAX-APP-GAMES-NATIVE-WORKER-QUALIFICATION-001.md).

SHA-256:

- Synthetic sports probe raw RGB stream (not retained): eff02e667bf1ba8dfd4270a7e11ee228ae9350bb3cc5b544505df76119523550. First frame native-render-probe.png: 71329db7f2c7bd8e2d708b156d3feae6360de0452bb0b65e50891306c24bb083.
- native-workers-recovery.json: 1455c8d51f43314b86227bf3e55faa9c00ab9164daf9dd0a49ae2adb84b90189. Synthetic Point Counter index 25ef5f104187eed95b5a1125951e26c4152707c79eb355ff659c8ae27b5f1a36, prior verdict PARTIAL.
- Web site.zip fccfa81a658ea154d2a6753e8e6fbbc21c9399b8ef935ed35012be75ac574739; manifest 4f7c112ad6fb9d88e1bf78ff7cc8134b22b2d922dfd1c9f32c47f6f846486af7.
- PWA site.zip 09cd62a968d3096e37892cf5ea7e66edbca337320b10396b9dc7da22363d9d27; manifest 8307ee8960790419fa1051221efcf10be35074cc995e26dc66afd569a79c3316.

[Operational profile](../config/nonproduction-readiness.json) unchanged: enabled=false, environment=nonproduction, max_spend_usd=0, external_distribution=false. No grant, binding, external delivery, signing, installation, paid resource, production action, push, merge or release.
