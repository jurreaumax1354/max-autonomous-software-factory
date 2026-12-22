<!-- coderabbit-ai-generated:v1 -->

# MAX-APP-GAMES-FIVE-TIER-MATRIX-001

MAX-APP-GAMES-UNIFIED-PIPELINE-001 · [Inventory](MAX-APP-GAMES-REPOSITORY-CAPABILITY-INVENTORY-001.md) · [Architecture](MAX-APP-GAMES-ARCHITECTURE-TRACEABILITY-001.md) · [23 stages](MAX-APP-GAMES-PRODUCTION-CAPABILITY-MATRIX-001.md) · **4/8** · [Adapters](MAX-APP-GAMES-PLATFORM-ADAPTER-MATRIX-001.md) · [Gates](MAX-APP-GAMES-LIFECYCLE-GATE-MATRIX-001.md) · [Acceptance test](MAX-APP-GAMES-ONE-INPUT-MULTI-OUTPUT-QUALIFICATION-001.md) · [Roadmap](MAX-APP-GAMES-IMPLEMENTATION-ROADMAP-001.md)

## One control plane, cumulative checks by feature

[ProductionTier](../src/factory/core/models.py) and [MAX-STANDARDS](standards/platform-qualification-matrix.md) stay intact. T5 uses the existing enterprise/immersive slot for complex commercial workloads; this planning label does not change the enum or imply every commercial game requires XR. T2 covers richer 2D and app workflows; T3 includes demanding 2D as well as 3D. Require review if artistic complexity, network or data handling exceeds the selected tier. Add applicable lower-tier checks and capability overlays (e.g. connected T3 graphics), never silently expand authorization.

| Tier / example source | Prior local evidence and rechecked job | Production burden and resource dependency | Destination-specific evidence still due |
|---|---|---|---|
| T1 Micro · F:src/factory/runtime/tier_micro.py | Queue Planner · synthetic-7253f326a4af45d7980909feef1a2d12 · priority/filter logic | Small CPU worker; functional boundaries, launch, invalid input, accessibility, repeatable offline run. Selene draft is a prospective simple branching case. | Touch, keyboard, small screens and cold start on Web and phones; no native wrapper assumed. |
| T2 Standard · F:src/factory/runtime/tier_standard.py | Progress Quest · synthetic-665295f95b2241118a5a682b34d67ae1 · SQLite progress | Isolated storage, deterministic progression, save corruption, migration, restore, interrupted updates, economy where used. | Web storage loss and offline upgrades, iOS/Android install and update preservation, accessible menus. |
| T3 Advanced · F:src/factory/runtime/tier_advanced.py | Orbital Survey · synthetic-41eabf529a884dd88d775c0e87b952ff · headless simulation | GPU and memory budget, asset compression, animation/physics determinism, shaders, frame-time distributions and stress scenes. | Mobile GPU/thermal and asset delivery tests; browser graphics fallback and context loss. MAX-CHESS scene is a source candidate, not proof of native rendering. |
| T4 Connected · F:src/factory/runtime/tier_connected.py | Session Sync · synthetic-6ff54d990e8b4a3082ad8eab5cab9d55 · isolated socket pairs | Approved service sandbox, authoritative state, multi-client load, identity isolation, reconnect, outage and data recovery. | Device backgrounding, network change and browser session behavior; ship backend requirements separately. No cloud or identity access inferred. |
| T5 Enterprise/Immersive · F:src/factory/runtime/tier_immersive.py | Immersive Replay · synthetic-8dd28a71ae7848539e26cf2e6a72ba21 · offline pose trace | Production-scale reliability, operational monitoring, incident recovery, load and long sessions. For XR add hardware, tracking loss and comfort review. | Verify device/runtime support, content limits, privacy, scale and recovery witnesses. Unsupported browser/headset combinations block that target. |

All rows **PASS** for prior local CLI and simulated cross-process scope, **PARTIAL** for production capability, **NOT VERIFIED** on the four requested destinations. Locate prior evidence under workspace output/atomic-full-chain/{job}/ (acceptance.json, manifest.json, audit.jsonl, report.json, trace.json and simulated receipt); results.json indexes the products. Reconciliation read all five current directories as COMPLETE. They are five different inputs, not one-input/four-output evidence.

## Common exit criteria

Record device and OS/browser versions, scene/test vectors, cold/warm timings, memory, storage and network budgets agreed before execution. Absent budgets or required hardware block the affected check. Run product regression and [human evaluation](standards/human-gameplay-qualification.md) separately. For games capture session/build/scenario, audience suitability, interaction accessibility, balance and defects; require accepted human findings when applicable. A non-game may mark gameplay inapplicable with rationale, never waive usability or accessibility. Keep simulator, emulated, hardware and human evidence separately attributable.
