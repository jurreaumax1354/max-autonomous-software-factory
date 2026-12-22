<!-- coderabbit-ai-generated:v1 -->

# Five-tier production — implementation and compatibility

Each product supplies trusted source, a first-party asset, an archive name
and a bounded executable acceptance sequence through the existing
`Scaffold` and `Case` interfaces. The catalog selects an exact scaffold key,
tier and target. Each job uses the existing `Objective`, authorization
boundary, task plan, build/test/repair policy, evidence trail, manifest and
completion rules. New scaffold identifiers are candidates; there are no
replacement relationships or automatic substitutions.

| Tier / catalog entry | Product scope and reusable seam | Focused behavior |
| --- | --- | --- |
| T1 / `queue-planner@1` | [Queue Planner](../src/factory/runtime/tier_micro.py): deterministic planning function over a validated queue and time budget | Priority/tie ordering, label filtering, constrained selection, invalid and duplicate input rejection |
| T2 / `progress-quest@1` | [Progress Quest](../src/factory/runtime/tier_standard.py): three-level offline progression and versioned SQLite saves | Independent-process save/load, checkpoint recovery, invalid state/schema refusal without rewriting the save |
| T3 / `scene-sim@1` | [Orbital Survey](../src/factory/runtime/tier_advanced.py): validated 3D scene and assets, deterministic collision and animation, versioned headless render boundary | Repeated frame results, collision transitions, malformed assets and bounds, local simulation metrics |
| T4 / `session-sync@1` | [Session Sync](../src/factory/runtime/tier_connected.py): versioned JSON frames over local socket pairs, authoritative per-session state and an identity boundary | Concurrent isolation, reconnect and sequence recovery, timeout, duplicate and malformed input refusal; no listeners |
| T5 / `immersive-replay@1` | [Immersive Replay](../src/factory/runtime/tier_immersive.py): versioned offline scene, device-source and audit-sink seams, pose interpolation | Time/motion bounds, shortest-arc heading, scenario recovery, role checks, local measurement; no hardware or enterprise access |

A build emits the same Python archive bytes regardless of file mtimes or
permissions. The existing delivery layout and manifest keys stay compatible;
artifact hashes naturally change when their bytes change. Command audit
records add `elapsed_ns`, an informational wall-time measurement. Audits and
manifests retain distinct job identity and are not expected to match between
builds. There is no new public Kernel interface, grant mechanism, production
engine, provisioning path or external adapter.

The existing [Implementation Control inventory](../src/factory/runtime/readiness.py)
now records ten first-party local components. Each new candidate is declared
`IMPLEMENTED`, pinned at version 1, and depends on the local Python standard
library and Git; T2 uses Python's SQLite module and T4 requires local socket
pairs. Per-job reports record authorized execution and evidence; no job
promotes catalog maturity. MAX-wide authority and synchronization remain
pending per the [Founder decision brief](e2e-007-catalog-decision.md).
