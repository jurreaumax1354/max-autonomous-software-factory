<!-- coderabbit-ai-generated:v1 -->

# MAX-NATIVE-REFERENCE-PRODUCT-EXTRACTION-001

**Standalone reference: PASS. Programme: PARTIAL.** On 23 December 2026 the static package ran independently in Chromium with the original MAX-CORE grid model. The package is a local reference, not a Factory-accepted release. No universal project format or platform exporter is implied.

Factory started clean at 8666a6060d54f9da7f9b4b95d8cfec66d6bc64c4. The local report commit is identifiable by `git log -1 --diff-filter=A --format=%H -- products/proof-world/build.mjs`. Earlier [source recovery](MAX-NATIVE-ENGINE-SOURCE-RECOVERY-001.md) and [worker evidence](MAX-APP-GAMES-NATIVE-WORKER-QUALIFICATION-001.md) remain intact.

| Workstream | Status | Evidence and boundary |
| --- | --- | --- |
| WS01 | PASS | Proof World source, host boundaries and revision history traced. |
| WS02 | PASS | A static browser host uses original MAX-CORE modules without Portal. |
| WS03 | PASS | Grid movement, collisions, invalid actions, state immutability and clock replay tested. |
| WS04 | PARTIAL | 2D render and input verified. Original Three.js scene remains Portal-only. |
| WS05 | PASS | Independent local save, reload, integrity and interrupted write tests. No D1 parity claim. |
| WS06 | PASS | Product-specific source and package inventory pinned; new reference identity explicitly scoped. |
| WS07 | PASS | Standalone browser launch, interaction and restoration demonstrated. Human playability unassessed. |
| WS08 | PARTIAL | U01 and U02 work; U03 input restrictions and U07 scope block manufacturing. |
| WS09 | BLOCKED | No approved Android or Apple SDK worker. |
| WS10 | PARTIAL | Recovered graph runs; no durable Factory worker integration. |
| WS11 | PARTIAL | Local restrictions retained; distributed freshness unresolved. |
| WS12 | PARTIAL | Standalone qualification passed. Portal environment suites unavailable. |

## Operator procedure

Run from Factory with Node 24.21.0 and a sibling max-portal checkout containing the pinned Git objects. No npm install, Portal backend or runtime credentials. Build into a new directory:

```sh
node products/proof-world/build.mjs ../max-portal /tmp/proof-world
node products/proof-world/test.mjs /tmp/proof-world
python3 -m http.server 8173 --bind 127.0.0.1 --directory /tmp/proof-world
```

Alternatively unzip proof-world.zip into an empty directory and run only the server from that directory without the directory option. Open http://127.0.0.1:8173/ in a modern browser. File URLs are unsuitable for ES modules. Use arrows or direction buttons, greet or help the guide, advance the clock or explicitly catch up. Close the tab to stop; no background simulation. Stop the server with Ctrl+C. Storage belongs to the exact browser origin; use a dedicated loopback origin. Changing ports creates a different save context.

## Source and architecture

Portal branch local/beemax-factory-interoperability-001 at 7205d487557dbe105c9640faceef37fdbd2e88aa supplies the model. The remote history includes 8b582a629674f5d74acd997827c5c40fd4672bec (persistent world), a1f7e7df4c927099684fafdbdb6479f8db24835f (draft recovery) and separate marketplace branch fbfe459d5741ca6438daa72f6dbee79652bea38f (session-fenced prepareProofWorld). The latter changes Worker persistence, not the three linked core modules. Source paths below are relative to max-portal unless linked to Factory.

- **Reusable:** [build.mjs](../products/proof-world/build.mjs) reads three Git blobs by revision, never the mutable working tree. Node transforms TypeScript into browser ES modules: max-core/world/proof.ts → simulation/engine.ts → state/value.ts under max-core. contracts/index.ts is type-only. No product-specific physics fork. Source access is required at build time only.
- **Extractable:** apps/pages/src/components/proof-world/ProofWorldPanel.tsx defines the 49-cell row-major projection, movement, guide, event and clock semantics. [world.js](../products/proof-world/app/world.js) validates local actions then calls createProofWorld, applyWorldAction, guideResponse and worldSimulation.advance. Unit grid movement, stationary collision at (3,3), boundaries 0–6 and resident at (5,5) are not general physics. Host entry advances at most 168 elapsed whole hours. No permission to enable an agent.
- **Replaceable:** [main.js](../products/proof-world/app/main.js) replaces React Router, GovernorLayout, API client and tab drafts with a single local Explorer in Crossroads. [index.html](../products/proof-world/app/index.html) and [map.css](../products/proof-world/app/map.css) use DOM, CSS and system fonts, no fetched assets. After a successful save, paint projects world → cells → responsive equal tiles and status. Guide and player can overlap. Day starts at 06:00, night at 18:00. No animation loop required. Keyboard handlers live only for the document lifetime.
- **Blocking for 3D only:** original WorldScene.tsx needs React, Three.js and WebGL. It creates meshes, hemisphere light, perspective camera (40°, position 8/11/13), minimum width 240, height 260, pixel ratio capped at 2. It renders per state change then disposes meshes, materials and renderer on cleanup. No Three.js installed; only the map view extracted. No change to MAX RENDER (IMPLEMENTED_UNQUALIFIED), sports renderer, MGR or MAX PLAY.
- **Optional governed host:** apps/worker/src/proof-worlds.ts uses staffIdentity, validated actions, D1 owner/request-key uniqueness and versioned state_json under 0039_proof_worlds.sql. API sessions, multi-world management, BEEMAX providers and database migrations remain with Portal. Never synchronize local saves to staff storage without a separately reviewed interface.

## Identity, persistence and evidence

Product-specific **proof-world-reference/v1**: new reference ID proof-world, version 1.0.0, entry index.html, source repository/revision, source SHA-256, Node version and output inventory in product.json. This version describes the extraction; the original ProofWorld.modelVersion remains 1. The repository and revision in product.json identify the upstream model; the Factory adapter files and separate hashes are listed in proof-world-reference-product.json. No source ownership or legal approval is inferred from hashing.

Local max.proof-world.v1 uses a JSON payload {world, version, updated} with SHA-256 and schema discriminator; version is the save revision and updated is Unix milliseconds. One exclusive Web Lock serializes comparison to the exact previous stored string. Write backup first, replace the primary in a single localStorage operation, then repaint. A rejected write leaves the last state visible. On malformed primary, a user can explicitly restore a verified previous record if present; missing or invalid backups do not authorize a reset. Stale tabs must reload. Checksums detect damage, not hostile edits by a writer with access. Browser clearing, storage eviction and physical power loss are outside the durability guarantee.

### Qualification

- [Seven Node tests](../products/proof-world/test.mjs) passed using synthetic inputs and actual compiled modules. Two persistence cases initially exposed missing Uint8Array.toHex on Node; replaced with portable hex conversion. Tests cover hashes, movement, edges, collision, invalid transitions, immutability, deterministic action replay, elapsed clock cap, map overlap, corruption, stale saves and interrupted publication.
- Original pure movement case from apps/worker/test/proof-worlds.test.ts passed unmodified assertions via Node assert (five checks). Cloudflare Vitest/D1 and tests/playwright/proof-world.spec.ts blocked by absent Portal dependencies. No installations. Full Portal integration and provider behavior not verified.
- Shared Chromium: 49 cells, (1,1) → (2,1), help, hour 8 → 9, reputation 2 and memory after reload. After a preview server interruption, restarted the listener and confirmed earlier state restored, then (3,2) → blocked at (3,3) and reload retained version 6. Initial browser harness JSON decoding corrected. proof-world.png documents this state. Browser interaction is not a human playability rating.
- Reused prior unchanged Factory regression evidence (19 intake, 18 discovery and five native-worker tests). New U01 register/reconcile and U02 discovery used the actual package tree. ZIP readback matched all eight files and the pinned directory snapshot. ZIP SHA-256 2de2f65cb92725eb16c6aa65bb31acd84d024297b433719eafb464f48a53b288. Intake 196165cd737252f4cac27217bafe62289dd3a90d62ca6a582822257496495a10; production plan 6cffe64b5fec964df48cd94802450ced7b18740c9207eeee051c3f0cbe20dc3c; execution plan 7c5a9516cbb6f5e7813ce1f5b60f383b158f18012b58d70baade3b214897b522.
- [U02](../src/factory/runtime/execution_plan.py) inferred static-web from index.html, not a verified engine. Web and web+pwa adapters discovered only. [U03](../src/factory/runtime/web_package.py) rejected markup (unsafe attribute); the restricted profile does not admit this ES-module graph. No PWA worker or install test. U07 consolidated discovery requires fixture-only rights, so it correctly rejected this real product. No relabeling. AAB, APK and iOS incompatible: no registered transformations. No manufacturing execution, qualification receipt or delivery.

## Coordination, workers and authority

MII source on Portal coderabbit/marketplace-commerce-instantiation/cf4d5e60 at fbfe459d5741ca6438daa72f6dbee79652bea38f: icvs/mii.ts resolves MAX-CORE before MAX-PHYSICS; icvs/mii-execution.ts executeMiiGraph ran synthetic callbacks with four-way concurrency, prerequisite fan-in, full and partial checkpoint reuse, interruption propagation and cycle rejection. It orders finished dependencies, not permission. apps/worker/src/mii-lifecycle.ts MiiLifecycle.checkpoints/execute reads actor-scoped access_audit records and writes with liveWriter. No database test, worker assignment, lease, cancellation or durable restart claim. Retain local Factory coordination. MII and Governor owners must confirm job, worker, scope, checkpoint identity, cancellation and teardown before integration.

Ubuntu Linux x86_64, no JDK 17, SDK 35, build tools 35.0.0, AAPT2, D8, Gradle, zipalign, bundletool, adb, emulator or KVM. No macOS, stable Xcode, Swift, Apple Clang, iPhoneOS SDK, actool, signing tools or simulator. Device access unverified. Both platform owners must separately supply approved workers. No native build, signing or store attempt.

[AuthorizationProviderV1 and check_provider](../src/factory/runtime/authorization.py) and [local acceptance](../src/factory/runtime/acceptance.py) unchanged. The package digest is an extraction record, not job acceptance. No worker assigned or execution authorized by planning. Distributed freshness remains PARTIAL pending Governor/evidence-custody conditional commit or authoritative receipt. No grants, external connections to destinations, provisioning, spending, deployment, push, merge or release. [Configuration](../config/nonproduction-readiness.json): enabled=false, environment=nonproduction, max_spend_usd=0, external_distribution=false.

### Evidence delivered in Outputs

- proof-world-source-inventory.json — path classifications, source hashes and history.
- proof-world-reference-product.json — full intake, task graph, source pins, artifact digests, rights scope and replay command. Substitute the unpacked path for /tmp/proof-world-12.
- native-workers-reference-extraction.json — native-worker-readiness/v1, generated with `PYTHONPATH=src python3 -m tools.native_workers`.
- mii-factory-integration-assessment.json — branch pins, bounded test command and unverified guarantees.
- proof-world.zip and proof-world.png — runnable local reference and browser evidence.

**Next:** Factory and MAX-GAMES owners should define a reviewed first-party ES-module recipe with a closed dependency inventory and separate non-fixture authorization. Verify the exact package through that recipe before pursuing export, 3D parity or PWA qualification.
