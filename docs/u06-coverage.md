<!-- coderabbit-ai-generated:v1 -->

# Universal capability coverage · U06

Basis: [execution report](MAX-APP-GAMES-UNIVERSAL-QUALIFICATION-001.md), [standard](u06-qualification-standard.md), [tests](../tests/test_universal_qualification.py). U01 and U02 provide inputs to all five profiles. No rating transfers across destinations.

| Capability | U01 intake | U02 discovery | U03 static Web / PWA | U04 Java AAB / APK | U05 Swift / Objective-C | Outstanding dependency |
|---|---|---|---|---|---|---|
| UQ-01 environment | Snapshot, locks | Host, engine, recipe, tool observations | Qualified locally: repeated ZIP comparison separately for both | Blocked by environment | Blocked by environment | Exact SDK, compiler and host images and independent native repeats |
| UQ-02 quality gates | Product type, scope and tier | Engine and target | Implemented: local Chromium, UI and MIME; PWA adds offline and update | Implemented: prerequisite checks only here | Implemented: prerequisite checks only here | Device QA, policy currency, security and accessibility testing |
| UQ-03 supply chain | File and asset SHA-256 | Dependency declarations, candidate pins | Partial: source inventory, observed build and ZIP | Partial: source and intended recipe | Partial: template and configuration hashes | Component bytes, license conflicts, transitive rights and owner review |
| UQ-04 performance | Asset sizes | Host resource flags | Partial: load time, package size, child build telemetry | Not verified on device | Not verified on device | Approved budgets, profiler and device measurements |
| UQ-05 privacy | Declarations | Platform selection | Partial: storage and network declarations | Partial: Android permission inventory | Partial: entitlements and missing manifest flag | SDK privacy, required-reason APIs, owner and legal decisions |
| UQ-06 recovery | Immutable checkpoint | Task dependencies | Qualified locally: replay, interrupt and tamper checks | Local preflight interruption and denial | Local cancellation boundary and injected failures | Durable MII cancellation, recovery and independent custody |
| UQ-07 evidence | Intake ID via checkpoint | Execution digest | Implemented: two distinct records with browser evidence | Implemented: two distinct blocked records | Implemented: one blocked record | Native success evidence and externally retained pins |

### Premium requirements

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4a0c6170acb37e26376036fc6e268673d119a6b0ec23732ed42f0547ea53aab5 -->

U07 §6 supplies the original names and authoritative mappings previously unavailable to U06. The requirements below use those definitions and the UQ responsibilities; no additional historical acceptance conditions are assumed. [U07 evidence](MAX-APP-GAMES-CONSOLIDATED-EXPORT-001.md) applies to one synthetic micro-app. Mapping alone grants no qualification.

| Original requirement and scope | Universal implementation | Apple | Other destinations | Test and observed evidence | Gap / external dependency |
|---|---|---|---|---|---|
| U05-P01 Reproducible Apple Build Environment: capture and compare equivalent build inputs | UQ-01 environment and compare | Xcode, compiler and SDK checks, deployment target and unsigned template pins | U03 browser/tool observations; U04 per-format tool requirements | U06 repeat test observed equal Web and PWA bytes in separate workspaces; U07 recorded missing native tools | Apple NOT VERIFIED: prepared Mac, approved image, SDK versions and two real archive runs |
| U05-P02 Advanced Quality Gates: select independent product and platform checks | UQ-02 gates, review and lifecycle | Identity, asset and archive checks | Android metadata and layout checks; browser interaction and offline checks | U05 invalid assets and structural fixtures; U07 independent Chromium checks and PWA cancellation | Device, policy, accessibility and complete product suites NOT VERIFIED; QA and owner evidence needed |
| U05-P03 Software Supply Chain: bind components, assets and provenance | UQ-03 supply and snapshot hashes | Pinned templates and icon evidence | U04 restricted inputs; Web file map and lock inspection | U06 altered lock, version conflicts and missing license tests; U07 source mutation rejected | Transitive component bytes and license rights NOT VERIFIED; owner inventory and independent custody required |
| U05-P04 Premium Game Manufacturing: Factory-wide gameplay and performance quality | UQ-04 workload profiles, performance budgets and independent human gate | Frame, memory, battery and device evidence required | Browser load and size observations; Android GPU and frame tests pending | U06 budget and game lifecycle tests separate smoke from human evidence. U07 tally interaction only | Premium game NOT VERIFIED on any target: game fixtures, approved thresholds, lab metrics and human playtesting needed |
| U05-P05 Apple Privacy and Compliance: inventory declarations and Apple-specific obligations | UQ-05 compliance and review flags | Entitlements, privacy manifest presence and required-reason gaps | Android permission checks; Web storage/network declarations | U06 invalid entitlement and permission mismatch tests; U05 template requires owner review | Apple API and SDK declarations, policy currency and legal approval NOT VERIFIED; U01 does not import arbitrary privacy manifests |
| U05-P06 Deterministic Failure Recovery: preserve transaction truth across failures | UQ-06 reconcile, audit, checkpoint and quarantine | Injected archive and export interruption | Android preflight failures; Web replay and interrupted acceptance | U07 cancelled PWA preserved Web; restart verified same index; missing index failed closed | Native postcommit recovery and distributed cancellation NOT VERIFIED; MII and Governor/custody guarantees pending |
| U05-P07 Premium Manufacturing Evidence: correlate decisions and proof per attempt | UQ-07 manufacturing-evidence/v1 | U05 blocked record, unsigned archive contract | Separate Play, Direct, Web and PWA records | U07 five independent evidence pins; changed manifest and missing record quarantined affected branch | Native success, hardware, human and operational evidence NOT VERIFIED; owner checkpoints and authorized lab runs required |

Tests: [Apple](../tests/test_ios_production.py), [Android](../tests/test_android_production.py), [Web and PWA](../tests/test_web_production.py), [universal](../tests/test_universal_qualification.py), [consolidated](../tests/test_consolidated_export.py).

<!-- /coderabbit-ai-generated:v1 -->

### Registration and reuse

- [U01](../src/factory/runtime/product_intake.py) and [U02](../src/factory/runtime/execution_plan.py) are authoritative local inputs. U03–U05 revalidate them. Keep the common [permission and commit boundary](../tools/destination_boundary.py); preserve target-specific package validators. Repeated runner source checks and job derivation are potential future shared helpers; do not change identity derivation for past jobs.
- [Native registration](../src/factory/quality/universal.py) accepts versioned planning descriptors for MAX RENDER, MAX PHYSICS ENGINE, MVE, MAX-SIM, MGR, MAX-ANIMATION, MAX-MOTION, MAX-CORE and MAX PLAY. All start PLANNED; no implicit invocation. Portal docs/architecture/max-shared-engine-architecture.md describes MAX-PHYSICS and MAX-RENDER roles. That is design evidence, not implementation equivalence. No historical engine recovery initiated.
- [MAX-SIM receipt verification](../src/factory/runtime/sim_distribution.py) is separate existing work. MAX PLAY and MGR runtime integrations are not verified. No MAX-native engine adapter or desktop manufacturing was implemented here.
- Static HTML is a bounded local recipe. Java, Swift and Objective-C are template-limited native candidates. Flutter, React/Vite, React Native, Unity, Unreal and other third-party families remain optional and unqualified here. No commercial engine is required by U06.
