<!-- coderabbit-ai-generated:v1 -->

# MAX-APP-GAMES-PRODUCTION-CAPABILITY-MATRIX-001

MAX-APP-GAMES-UNIFIED-PIPELINE-001 · [Inventory](MAX-APP-GAMES-REPOSITORY-CAPABILITY-INVENTORY-001.md) · [Architecture](MAX-APP-GAMES-ARCHITECTURE-TRACEABILITY-001.md) · **3/8** · [Tiers](MAX-APP-GAMES-FIVE-TIER-MATRIX-001.md) · [Adapters](MAX-APP-GAMES-PLATFORM-ADAPTER-MATRIX-001.md) · [Gates](MAX-APP-GAMES-LIFECYCLE-GATE-MATRIX-001.md) · [Acceptance test](MAX-APP-GAMES-ONE-INPUT-MULTI-OUTPUT-QUALIFICATION-001.md) · [Roadmap](MAX-APP-GAMES-IMPLEMENTATION-ROADMAP-001.md)

## Twenty-three stages at the inspected baseline

Verdicts concern the reusable pipeline unless explicitly limited. Evidence IDs: L = [local runtime](../src/factory/runtime/local.py); C = [catalog](../src/factory/runtime/readiness.py); Q = [qualification design](standards/max-standards-architecture.md); A = [atomic tests](../tests/test_atomic_acceptance.py); D = [destination tests](../tests/test_destination_verification.py); P paths use the inventory. Proposed work package IDs refer to the roadmap.

| # | Capability | Verdict · maturity | Evidence, missing proof and accountable work |
|---|---|---|---|
| 01 | Intake | PARTIAL · implemented | L Objective, Submission.parse accept bounded synthetic data. Factory U01 validate completed imports. |
| 02 | Source import or generation | PARTIAL · locally tested | L write_source and build use registered source and approved cache only. U01 resolve product roots, dependency closure and provenance. |
| 03 | Product identity and initialization | PARTIAL · locally tested | L initializes temporary Git; no authenticated catalog link. Umbrella/Factory U01 pin ownership and IDs. |
| 04 | Requirements and configuration | PARTIAL · implemented | F:config/factory.json and fixed acceptance vectors. U01 version operator choices, policies and budgets. |
| 05 | Architecture and technology selection | PARTIAL · implemented | C select_scaffold checks exact tier/target. U02 add reviewed engine probes and unsupported combinations. |
| 06 | Assets and resources | PARTIAL · locally tested | L checks about.txt and source; U02 inventory fonts, media, rights and transformations. |
| 07 | Runtime and engine integration | PARTIAL · locally tested | Python CLI engines; separate Flutter and Vite source. U03 integrate one real recipe; no generic runtime assumption. |
| 08 | Platform selection/configuration | NOT IMPLEMENTED · designed | No frozen destination set in singular Objective. U01/U02 validate explicit selections. |
| 09 | Shared orchestration | PASS · cross-process tested for synthetic jobs | FactoryInbox.run_next and [five-tier tests](../tests/test_five_tier_production.py). Multi-target dependency scheduling remains U02. |
| 10 | Platform-specific compilation | PARTIAL · implemented outside Factory | P:scripts/validate-selene.sh and Marketplace Web build; native project scaffolds only. U03–U05 isolate workers. |
| 11 | Build verification | PARTIAL · locally tested | L checks source, build and execution; U03–U05 independent artifact inspection on target hosts. |
| 12 | Package generation | PARTIAL · locally tested | L build_archive creates Python archives. U03–U05 produce Web, APK, AAB, iOS packages. |
| 13 | Submission assets | NOT IMPLEMENTED · designed | Example icons are inputs only. U06 capture build-linked screenshots, icons and localized descriptions. |
| 14 | Signing and identity | NOT IMPLEMENTED · scaffolded product settings | Selene placeholders. U04/U05 owner-controlled signer integration and independent identity checks. |
| 15 | Automated QA | PASS · locally tested for bounded cases | F:tests/test_tier_qualification.py; separate product tests exist. U03–U06 consume independent product suites. |
| 16 | Runtime/device/browser compatibility | PARTIAL · historical Web checks | P:MAX-CHESS-REMEDIATION-002/TEST-RESULTS.md is revision-specific. U06 collect current matrix. |
| 17 | Security, privacy and accessibility | PARTIAL · documented plus limited tests | Q, scoped historical axe checks. U06 verify dependencies, permissions, SDK behavior, disclosures and human findings. |
| 18 | Performance | PARTIAL · locally tested | L command timing is build telemetry; U06 define product budgets and measure on named devices. |
| 19 | Integrity and reproducibility | PASS · locally tested for CLI | A and test_archive_ignores_filesystem_metadata. U07 repeat per destination with signing variance isolated. |
| 20 | Destination validation | PARTIAL · cross-process simulation | D and [SIM tests](../tests/test_sim_distribution.py) verify outcome contracts. U03–U06 add real package validators. |
| 21 | Export and delivery | PARTIAL · implemented | L HANDOFF.txt and single manifest. U07 aggregate only accepted outputs and include failure ledger. |
| 22 | Gate A | PARTIAL · locally tested | A validates one local product. U07 require all selected mandatory outputs and applicable human evidence. |
| 23 | Authorized Gate B | PARTIAL · cross-process SIM | [Chain tests](../tests/test_full_chain.py) separate simulation permission. External account and outcome **NOT VERIFIED**. U08 separate authority. |

No target platform has earned platform-qualified, operational or externally published status from this evidence. No destination build was attempted in this audit, so missing tools are blockers, not failed builds.
