<!-- coderabbit-ai-generated:v1 -->

# E2E-007: production tier qualification gap matrix

**WS-E: PARTIAL.** Preserve the five executable local Python scaffolds and
their accepted checks. No production engine, hardware, or external environment
was selected or approved in this package. Requirements below are prospective
qualification criteria, not results or approval to start tests. Godot, ENet
and OpenXR are **evaluation candidates** inherited from
[E2E-006](e2e-006-operational-qualification.md); no current version support,
integration readiness, or approved target is inferred.

## Accepted evidence

E2E-005 built all five executable archives. E2E-006 ran additional behavioral
checks on the delivered archives at
`01a2e1680ef06e7754cd55cf3a9a1933a81e81b0`. Reuse those results for the
unchanged local target; rerun the affected checks when code, dependencies, the
test environment or acceptance criteria change.

| Tier and existing scaffold | Verified local scope |
| --- | --- |
| Micro — `unit-converter@1` | Python CLI conversion and fractional/affine checks; earlier fixture demonstrated bounded repair and retest. |
| Standard — `progress-log@1` | Python/SQLite persistence across invocations, directory isolation and database integrity. |
| Advanced — `motion-lab@1` | Headless deterministic XYZ motion, ground clamp and velocity bounds. No renderer. |
| Connected — `loopback-relay@1` | Local socket-pair exchange and concurrent session isolation. No listener or external network. |
| Enterprise/Immersive — `pose-replay@1` | Offline trace replay with continuity across a keyframe. No XR runtime, headset or controller evidence. |

## Production qualification matrix

**Local candidate** means the check can be prepared or run in a bounded local
fixture once a product objective, toolchain and acceptance criteria exist.
**Approval-gated** means the named owner must provide the specific environment,
devices or authority. Neither designation confers operational readiness.

| Tier / requirement | Engine and proposed platform | Dependency and environment | Responsible owner and approval | Required verification evidence → unblocks |
| --- | --- | --- | --- | --- |
| Micro — functional correctness, input responsiveness and stability | Existing Python CLI for a CLI objective; evaluate Godot or a product-selected frontend for interactive desktop/web/mobile | Local candidate: product fixtures, malformed-input and failure cases, reproducible build and input-latency cases | Product owner selects objective, engine, target inputs and acceptable latency/stability limits; Factory maintainer pins toolchain | Acceptance report tied to build, repeat build digest and input-to-response timings → Micro technical quality for that target |
| Micro — compatibility and install/package behavior | Product-selected pinned CLI/UI toolchain; actual approved OS/browser/device matrix | Approval-gated: target runtimes/devices, export templates where applicable, signing if required, clean install/upgrade workspace | Product and platform environment owners approve platform matrix and signing/install test path | Package digest, install/start/upgrade logs and compatibility results per target → local Gate A evidence for that product; no destination approval |
| Standard — progression, saves and economy | SQLite for local persistence where applicable; product-selected UI/engine for desktop, web or mobile | Local candidate: versioned save fixtures, migrations, interruption/restore cases, progression/economy rules and regression set | Product owner approves progression, save and economy invariants (or records non-applicability); Factory maintainer approves synthetic fixtures | Before/after state and migration logs, interruption recovery, reconciliation/invariant and regression reports → Standard data and progression qualification |
| Standard — UI and accessibility | Product-selected frontend/engine on supported browsers/devices | Local candidate: component and keyboard scenarios; approval-gated: representative devices, assistive technology, participants where required | Platform owner provides device/assistive matrix; product owner approves applicable accessibility criteria and human review | Scenario to build/device evidence, accessibility findings and human evaluation where required → Standard experience qualification |
| Advanced — rendering, physics, animation and optimization | Evaluate pinned Godot on selected desktop/mobile/web targets | Local candidate: deterministic scenes, collision acceptance, animation events, asset size and memory budgets; approval-gated: representative GPU/device and platform exports | Product owner approves engine and scenes; environment owner supplies approved target GPU/driver/device matrix and profiling test window | Per-scene physics/animation results, rendering captures, frame-time and memory samples, asset/provenance/optimization records → Advanced platform and performance qualification |
| Connected — server authority, synchronization and persistent state | Evaluate Godot ENet for a game; product-selected server and client stack for the approved target | Local candidate only after engine selection: isolated synthetic server/client harness and deterministic reconnection/fault fixtures; approval-gated: authorized segmented test host, shared state and network/load environment | Product owner approves multiplayer semantics and state invariants; environment/security owners approve endpoint isolation, authority rules and test traffic | Client/server traces, authoritative-state comparisons, disconnect/rejoin outcomes and recovered-state integrity → Connected synchronization and recovery qualification |
| Connected — latency, load, abuse prevention and security | Same pinned client/server stack on approved target network | Approval-gated: bounded traffic profiles, inert synthetic identities, load limits, telemetry and approved defensive verification | Environment/security owners authorize isolation, synthetic workloads and defensive checks; product owner sets tolerances | Latency/load distributions, approved abuse-control and access-denial results, monitoring and failure-correlation records → Connected network readiness |
| Enterprise — simulation validity, scale, security, resilience and monitoring | Product-selected simulation/runtime and deployment stack on designated nonproduction environments | Local candidate: deterministic replay and fault-state models; approval-gated: representative isolated topology, synthetic load, monitoring, recovery and evidence retention | Enterprise product owner approves validation reference and scale/reliability criteria; environment/security owners approve topology, fault window and audit handling | Model comparison to reference, load and stability logs, recovery and observability evidence, defensive verification and data-integrity checks → Enterprise operational readiness assessment |
| Immersive — tracking, interaction, VR/AR comfort and device performance | Evaluate Godot OpenXR with a compatible runtime and selected device targets | Local candidate: trace scenarios and tolerance checks; approval-gated: actual devices/controllers, supported runtime, consenting test participants and defined session safeguards | Product owner approves device/comfort/accessibility criteria; device owner allocates hardware; accountable human reviewer validates sessions | Device/interaction traces, frame and tracking measures, comfort/accessibility observations and defect disposition tied to build → Immersive experience and device qualification |

## Common completion inputs and next action

Each tier inherits the [technical and gameplay quality requirements](standards/gameplay-qualification.md)
and applicable [platform profiles](standards/platform-qualification-matrix.md).
Product owner and QA must pin approved profile versions and review source
freshness, applicability, asset/dependency provenance, security/privacy,
accessibility, stability and packaging evidence for the chosen build. For
human-played games, include
[human gameplay evidence](standards/human-gameplay-qualification.md) covering
controls, clarity, difficulty, collision, feedback, balance and completion,
with save/recovery where applicable. Automation does not replace that review.
Versioned manifests and exact artifact/qualification evidence support
[Gate A](standards/gate-qualification-requirements.md); Gate B still requires
independent destination evidence.

**Next Founder decision:** choose one product objective, intended tier and
target(s); name the product, QA and environment owners; and approve the engine
selection process and qualification criteria for that scope. Those owners can
then pin versions, name runnable local fixtures and designate gated hardware or
test hosts. This unblocks a concrete production qualification plan without
altering the passed local scaffold evidence.
