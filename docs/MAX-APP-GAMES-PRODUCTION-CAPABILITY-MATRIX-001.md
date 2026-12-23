<!-- coderabbit-ai-generated:v1 -->

# MAX-APP-GAMES-PRODUCTION-CAPABILITY-MATRIX-001

MAX-APP-GAMES-UNIFIED-PIPELINE-001 · [Inventory](MAX-APP-GAMES-REPOSITORY-CAPABILITY-INVENTORY-001.md) · [Architecture](MAX-APP-GAMES-ARCHITECTURE-TRACEABILITY-001.md) · **3/8** · [Tiers](MAX-APP-GAMES-FIVE-TIER-MATRIX-001.md) · [Adapters](MAX-APP-GAMES-PLATFORM-ADAPTER-MATRIX-001.md) · [Gates](MAX-APP-GAMES-LIFECYCLE-GATE-MATRIX-001.md) · [Acceptance test](MAX-APP-GAMES-ONE-INPUT-MULTI-OUTPUT-QUALIFICATION-001.md) · [Roadmap](MAX-APP-GAMES-IMPLEMENTATION-ROADMAP-001.md)

## Twenty-three stages at the inspected baseline

Verdicts concern the reusable pipeline unless explicitly limited. Evidence IDs: L = [local runtime](../src/factory/runtime/local.py); C = [catalog](../src/factory/runtime/readiness.py); Q = [qualification design](standards/max-standards-architecture.md); A = [atomic tests](../tests/test_atomic_acceptance.py); D = [destination tests](../tests/test_destination_verification.py); P paths use the inventory. Proposed work package IDs refer to the roadmap.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:e8f8efac40acb792b5678161d1baa5638b924e70bd73d88c834a841ddb2b2fa4 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:062df1ca5d12f3e2233e01660b62105546dafdc9e46610260aa9861276cc2f21 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:92073a8f1bd9f3d10061a3d09d1b5a3916e86a1a6d9a76939344a12b890a054a -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:133af23bd97cef5a3419a1c8243e9aa4b669ed1b97b2c878daf602292b6f3a0b -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:bcbc3f3c84c8f4ade2ec0d3c1123da220f6f84fea5bdd0b311ef3e3c3d789cea -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:76c55e8175ee277fe0f2b1ffe3dfac5e96ee8c01af38d2d4cc07b9e733240354 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:2e5a701cede47058ff5bae0a48215da9e14eb3c8d25925e256c368b73a88bbf8 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:b54b19a566add43b22af9a9a1d429eed21899a26b1bc5554973f419457d68353 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:2425ea2b54a49c3c50671101a1913ef9150fd8d3b83ef731373cac64e0e032a6 -->

| # | Capability | Verdict · maturity | Evidence, missing proof and accountable work |
|---|---|---|---|
| 01 | Intake | PASS · locally tested U01 | [Directory and ZIP imports](MAX-APP-GAMES-INTAKE-PLAN-001.md) produce planning records only. L Objective and Submission remain separate. |
| 02 | Source import or generation | PARTIAL · locally tested | [Snapshot inspection](../src/factory/runtime/source_snapshot.py) inventories sources and direct npm declarations; U02 detects supported project markers; independent dependency closure outstanding. L still uses registered sources. |
| 03 | Product identity and initialization | PARTIAL · locally tested | [U01](../src/factory/runtime/product_intake.py) pins operator-declared IDs, origin and rights reference. Independent Umbrella verification outstanding. |
| 04 | Requirements and configuration | PARTIAL · locally tested | U01 hashes configuration and records undeclared requirements. U02 records required profiles and unresolved resource ceilings. |
| 05 | Architecture and technology selection | PARTIAL · implemented | C select_scaffold remains intact. [U02](MAX-APP-GAMES-ENGINE-ADAPTER-DISCOVERY-001.md) detects engines, pins recipes and rejects unsupported combinations. |
| 06 | Assets and resources | PARTIAL · locally tested | L checks about.txt and source; U02 inventory fonts, media, rights and transformations. |
| 07 | Runtime and engine integration | PARTIAL · locally tested | Python CLI engines; separate Flutter and Vite source. [U03](u03-web-operator.md) executes restricted static Web only; Flutter and Vite remain blocked. |
| 08 | Platform selection/configuration | PARTIAL · locally tested | [Intake tests](../tests/test_product_intake.py) cover immutable selections and distinct PWA requirements. U02 probes host tools and resolves planning descriptors only. |
| 09 | Shared orchestration | PASS · cross-process tested for synthetic jobs | FactoryInbox.run_next and [five-tier tests](../tests/test_five_tier_production.py). U02 plans isolated parallel branches; live scheduling remains blocked. |
| 10 | Platform-specific compilation | PARTIAL · restricted native adapters | P:scripts/validate-selene.sh and Marketplace Web build; native project scaffolds only. [U04](u04-execution-report.md) adds isolated Android SDK commands, blocked before compilation. |
| 11 | Build verification | PARTIAL · locally tested | L checks source, build and execution; U03 local Web; U04/U05 native verification remains blocked. |
| 12 | Package generation | PARTIAL · locally tested | L build_archive creates Python archives. U03 produces verified Web and PWA ZIPs. U04 AAB and APK adapters are unqualified pending native tooling. [U05](u05-execution-report.md) exercises archive structure and ZIP integrity on synthetic data only. |
| 13 | Submission assets | NOT IMPLEMENTED · designed | Example icons are inputs only. U06 capture build-linked screenshots, icons and localized descriptions. |
| 14 | Signing and identity | PARTIAL · implemented, unverified signing | [U04 test-only policy](u04-android-operator.md); SDK signing not exercised, no production credentials. [U05](u05-ios-operator.md) allows unsigned archives only. |
| 15 | Automated QA | PASS · locally tested for bounded cases | F:tests/test_tier_qualification.py; separate product tests exist. [U06](u06-qualification-standard.md) selects gates and scopes local test evidence; product suites remain required. |
| 16 | Runtime/device/browser compatibility | PARTIAL · historical Web checks | P:MAX-CHESS-REMEDIATION-002/TEST-RESULTS.md is revision-specific. U03 adds Chromium synthetic smoke and [offline PWA](u03-pwa-qualification.md); U06 needs physical devices. |
| 17 | Security, privacy and accessibility | PARTIAL · documented plus limited tests | Q, scoped historical axe checks. U06 inventories dependencies, permissions and declarations; SDK behavior, disclosures and human review remain open. |
| 18 | Performance | PARTIAL · locally tested | L command timing is build telemetry; U06 supports explicit budgets and browser observations; device measurements remain open. |
| 19 | Integrity and reproducibility | PASS · locally tested for CLI | A and test_archive_ignores_filesystem_metadata. U03 repeated ZIP and manifest digests with fixed intake; U07 repeat for native outputs. |
| 20 | Destination validation | PARTIAL · cross-process simulation | D and [SIM tests](../tests/test_sim_distribution.py) verify outcome contracts. [U06 coverage](u06-coverage.md) separates package checks from runtime, policy and human qualification. |
| 21 | Export and delivery | PARTIAL · implemented | [U07](MAX-APP-GAMES-CONSOLIDATED-EXPORT-001.md) indexes five branches under one plan. [Parallel review](MAX-AAAS-FACTORY-PARALLEL-CONSTRUCTION-001.md) verifies local Web/PWA package and runtime evidence independently; [counter/v1](MAX-APP-GAMES-COMMON-SOURCE-NATIVE-QUALIFICATION-001.md) derives reviewed Android and iOS inputs. Native builds, device tests and external delivery blocked. |
| 22 | Gate A | PARTIAL · locally tested | A validates one local product. U07 reconciles per-job acceptance without inferring destination or game qualification. |
| 23 | Authorized Gate B | PARTIAL · cross-process SIM | [Chain tests](../tests/test_full_chain.py) separate simulation permission. External account and outcome **NOT VERIFIED**. U08 separate authority. |

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4f93b8984081deaf9c800e802eabda47c00f7f92057207df91748a0a1f189316 -->

U03 locally qualifies restricted synthetic Web and PWA outputs only. Physical devices, complete platform policies, operational use and external publication remain unverified.

<!-- /coderabbit-ai-generated:v1 -->
