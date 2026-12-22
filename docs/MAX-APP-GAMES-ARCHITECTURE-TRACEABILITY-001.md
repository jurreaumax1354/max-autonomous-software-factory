<!-- coderabbit-ai-generated:v1 -->

# MAX-APP-GAMES-ARCHITECTURE-TRACEABILITY-001

MAX-APP-GAMES-UNIFIED-PIPELINE-001 · [Inventory](MAX-APP-GAMES-REPOSITORY-CAPABILITY-INVENTORY-001.md) · **2/8** · [23 stages](MAX-APP-GAMES-PRODUCTION-CAPABILITY-MATRIX-001.md) · [Tiers](MAX-APP-GAMES-FIVE-TIER-MATRIX-001.md) · [Adapters](MAX-APP-GAMES-PLATFORM-ADAPTER-MATRIX-001.md) · [Gates](MAX-APP-GAMES-LIFECYCLE-GATE-MATRIX-001.md) · [Acceptance test](MAX-APP-GAMES-ONE-INPUT-MULTI-OUTPUT-QUALIFICATION-001.md) · [Roadmap](MAX-APP-GAMES-IMPLEMENTATION-ROADMAP-001.md)

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a62614dc8351dd2d9f09a82c8dc1804a7cce3603681bb042e1da94ac56c3d929 -->

## Architecture decision

**MAX AUTONOMOUS APP & GAMES FACTORY** owns independent intake, manufacturing, builds, packaging, qualification, delivery and separately authorized deployment. It has its own repository, backlog, tests and acceptance history. Local operation without Portal is demonstrated for bounded Python products; autonomous operational deployment is unverified. Portal-OS1 management is optional. The absence of a UI never relaxes Governor requirements. A governed provider can be required without requiring Portal as the production runtime.

MAX-GAMES is a customer and broader game ecosystem. Its creative orchestration, simulation worlds, product roadmap and MGEOS responsibilities stay there. MAX-APPS owns application products and ecosystem capabilities. They and other authorized producers supply source plus rights and consume evidence through the same contract. MAX-BRIDGE supplies platform integrations under Factory orchestration. MAX-CORE provides reviewed common technical capabilities. The proposed Games Lane pipeline in P:docs/architecture/max-games-production-pipeline.md informs customer interfaces only. Neither Games ownership of the Factory nor a compulsory Portal host follows from that proposal.

### Historical requirement reconciliation

The ten IDs are Founder-supplied. The original texts, order of technical milestones within them and completion evidence have not been established. The first ten rows are open evidence obligations, not invented titles. Later rows trace distinct recovered requirements and continuity; they are not retroactive AF assignments.

| Historical requirement | Original WP | Existing implementation | Current status | Remaining work |
|---|---|---|---|---|
| Original scope unknown | MAX-AF-001 | No attributable revision | NOT RECOVERED | Obtain dated brief, acceptance and source reference for this ID |
| Original scope unknown | MAX-AF-002 | No attributable revision | NOT RECOVERED | Obtain dated brief, acceptance and source reference for this ID |
| Original scope unknown | MAX-AF-003 | No attributable revision | NOT RECOVERED | Obtain dated brief, acceptance and source reference for this ID |
| Original scope unknown | MAX-AF-004 | No attributable revision | NOT RECOVERED | Obtain dated brief, acceptance and source reference for this ID |
| Original scope unknown | MAX-AF-005 | No attributable revision | NOT RECOVERED | Obtain dated brief, acceptance and source reference for this ID |
| Original scope unknown | MAX-AF-006 | No attributable revision | NOT RECOVERED | Obtain dated brief, acceptance and source reference for this ID |
| Original scope unknown | MAX-AF-007 | No attributable revision | NOT RECOVERED | Obtain dated brief, acceptance and source reference for this ID |
| Original scope unknown | MAX-AF-008 | No attributable revision | NOT RECOVERED | Obtain dated brief, acceptance and source reference for this ID |
| Original scope unknown | MAX-AF-009 | No attributable revision | NOT RECOVERED | Obtain dated brief, acceptance and source reference for this ID |
| Original scope unknown | MAX-AF-010 | No attributable revision | NOT RECOVERED | Obtain dated brief, acceptance and source reference for this ID |
| Independent repository, initial governance, private ownership and protections | MAX-FACTORY-GITHUB-001/005/006 | F root and recorded Founder selection; see Inventory | PARTIAL | Confirm owner controls independently; no new repo |
| One idea, one product repository, one initial lifecycle; classify, coordinate, test, package and deliver through five tiers | MAX-FACTORY-INIT-001 | 472df2e README and typed contracts | PARTIAL | Preserve product repositories on import and update; U01 |
| Versioned standards, technical and human experience evidence, repository and platform qualification, independent gates | MAX-AUTO-FACTORY-DISC-001 revisions 2/2.1; reconciliation and close | 3317a96, e9b658d, 1628abe, 7c842fc | Documented | U06/U07; retain reserved Founder decisions |
| Scoped execution without routine intervention; no authority expansion | AUTH integration, refinement and reconciliation | 6a4d523, c2a7ae6, 6e413f0 | Designed then partially exercised | Keep five permissions and owner controls |
| Build, bounded repair, isolation, evidence, readiness, five executable tiers | AUTONOMY-E2E-001…007 and FIVE-TIER-PRODUCTION-001 | b67e5fb, 8a33b08, ae15c03, 90fa62e, b85d906, 01a2e16, 6739fec, 1d17624 | Locally tested | U02–U06 extend targets without replacing orchestrator |
| Destination truth, SIM receipts, BEEMAX readback and scoped ICV | Operational integration, SIM, interoperability, ICV and full chain | 51fcbd7, 33d27f7, ada12f6, 0695c5f, e3018aa | Cross-process synthetic | Govern transport, identity and receipt trust |
| Owner readiness, independent attestation, durable intake | Connection readiness, owner approval and evidence intake | 6e0bf97, 34ff41e, 6b1909a | Offline only | Independent evidence from six owners |
| Existing Governor translation and durable acceptance | Governor verification, bridge and atomic acceptance | 01f1164, b8543b3, d12bbd6 | Local qualified; distributed PARTIAL | Conditional commit or authoritative receipt |
| Games and apps from concept to reviewed platform releases | Games Lane proposal; no AF attribution | Selene and Chess product code; no evidenced general app importer | PARTIAL | Preserve optional idea generation upstream. Add completed source intake, Direct APK alongside Play, and separate PWA qualification per current directive |

For each recovered AF record retain the unaltered source, provenance, digest, author and date; split into requirement IDs, attach code and test revisions, compare with these rows and document any explicit superseding decision. Keep unmatched requirements open. Escalate conflicts before implementing the affected step. No historical requirement is retired by this blueprint.

<!-- /coderabbit-ai-generated:v1 -->

The product is the independent production and export pipeline. One approved source revision enters once; the operator selects destinations once. Shared inspection runs once. Independent builds, signing preparation, validation and evidence are still necessary. A binary alone cannot supply missing source or engine support. The following interfaces are design proposals unless marked existing. F and P refer to the inventory.

```mermaid
flowchart TD
  Sources[MAX-GAMES / MAX-APPS / completed import] --> Intake[Factory intake]
  Umbrella[Umbrella identity and rights] --> Intake
  Intake --> Plan[One source digest and production plan]
  Plan --> Bridge[MAX-BRIDGE destination contracts]
  Bridge --> IOS[iOS App Store]
  Bridge --> Play[Google Play AAB]
  Bridge --> Direct[Android Direct APK]
  Bridge --> Web[Web]
  Web --> PWA[Optional PWA profile]
  IOS & Play & Direct & Web & PWA --> Verify[Independent checks per selected output]
  Verify --> Commit[Factory acceptance and Gate A evidence]
  Commit --> Export[Consolidated export or partial report]
  Export -. separate permission .-> Sim[MAX-SIM]
  Export -. AUTH-4 .-> Ext[External distribution]
  Governor[Governor authority] --> Plan
  Governor --> Commit
```

## Source-to-interface decisions

| Boundary | Existing behavior | Blueprint |
|---|---|---|
| Catalog → Factory | F:src/factory/core/models.py Project, JobId and ProductionTier; Umbrella catalog service NOT VERIFIED | Ingest an immutable identity and rights reference with project, owner, source revision and approved platform ID mappings. Keep original repository. Do not create a product repository for an import or fork for each target. |
| Independent operator → Factory | F:tools/synthetic_factory.py main and F:tools/five_tier_qualification.py run_product use known inputs only | Add local CLI/library plan and export entry points. No Portal startup, D1, cloud, account or network requirement for inspection. Independent operation does not bypass Governor; deny protected work if authority cannot be established. |
| BEEMAX / ICV → job | P:apps/worker/src/bemax/tools/python-factory.ts PythonFactoryTransport; F:src/factory/runtime/bemax_interop.py Submission, FactoryInbox, GrantResolver; F:src/factory/runtime/icv_inspection.py Inspection | Preserve synthetic v1 and singular target. Optional BEEMAX management client can request approved target jobs and read correlated evidence. P:icvs/project-plan.ts lists draft capabilities; no compiler permission. Require real assignment, capability, lease and execution environment. |
| Portal product workflow | P:apps/worker/src/routes/projects.ts projectsApi enforces owned completed MAX-GAMES handoff; P:apps/worker/src/factory.ts ProductFactoryActor requests executor work. P:icvs/engines.ts validateEvidence and P:icvs/releases.ts validatePackage link build and QA digest to marketplace metadata. | Reuse matching rules as test vectors. Portal actor owns its own workflow; no automatic forwarding to Python, app route, generic native builder or marketplace entitlement. Separate Portal UI may later consume the local contract through approved transport. |
| Engine → MAX-BRIDGE | F:src/factory/runtime/scaffolds.py fixed programs; P:max-core/adapters/ios/index.ts, P:max-core/adapters/android/index.ts and P:max-core/adapters/web/index.ts delegate to host capabilities | Engine recipes own source-specific transformations, tool invocations and outputs. MAX-BRIDGE owns destination requirements and adapter semantics; Factory schedules work, checks authority and independently validates. No generic transcompiler. MAX-CORE portable event/provenance conventions are candidates; no mandatory TS runtime in Python. |
| Evidence → delivery | F:src/factory/delivery/contracts.py ArtifactManifest, ReleaseManifest, ProductDeliveryPackage, PlatformAdapter.distribute | Extend through a reviewed parallel **package interface** with no publish method. Existing distribute remains an authorization-gated boundary. Reuse F:src/factory/runtime/acceptance.py for its supported local scope only. |
| Simulation | P:max-core/simulation/engine.ts SimulationModel; P:apps/worker/src/max-sim-distribution.ts simulateDistribution | Optional post-export simulation. Existing model checks a specific manifest shape. Require compatibility tests before introducing new package formats. |

## Proposed production-plan/v1

- Input: source locator under an approved root, immutable revision, product ID and version, project, repository owner, rights references, tier and features, lockfiles, engine hints, selected targets and profiles, acceptance checks, limits and authorization references. Reject unknown keys or silent fallback. Inspect before executing source code. Reject traversal, escaping links, ambiguous roots and incomplete dependency closure.
- Output: parent job, request/correlation IDs, canonical SHA-256 input tree and dependency inventory, approved configuration digest, recipe and profile versions, per-target prerequisites, scope and findings. Persist ordered paths and byte digests, not host paths or secrets. One initial manufacturing lifecycle per product. Target attempts are isolated tasks within it, not independent product lifecycles.
- Each work unit binds parent, unique execution job, plan digest, destination, attempt and workspace. Use explicit approved mapping where v1 needs a job per target. No implicit reuse of single-job grants. Separate output directories; cache only verified immutable dependencies or compilation inputs. Never share mutable build trees or reuse signing decisions.
- Keep F:docs/architecture/kernel-contracts.md concepts QualificationRequirement, PlatformQualificationProfile, QualificationEvidence, QualificationResult, GameplayQualification, ProductCompletionGate and DistributionCompletionGate. They are design contracts, not seven proven operational services. The target evidence sidecar references them without extending the fixed v1 manifest or changing existing APIs. Compatibility review precedes implementation.
