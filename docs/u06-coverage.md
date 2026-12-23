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

No definitions for U05-P01 through U05-P07 were found in the two checkouts, the U05 brief or staged inputs. These are unresolved references. The numbered UQ rows above are independently evaluated; ordinal position is not evidence of equivalence.

| Identifier | U01 | U02 | U03 | U04 | U05 | Required evidence |
|---|---|---|---|---|---|---|
| U05-P01 | Not verified | Not verified | Not verified | Not verified | Not verified | Original definition and acceptance test |
| U05-P02 | Not verified | Not verified | Not verified | Not verified | Not verified | Original definition and acceptance test |
| U05-P03 | Not verified | Not verified | Not verified | Not verified | Not verified | Original definition and acceptance test |
| U05-P04 | Not verified | Not verified | Not verified | Not verified | Not verified | Original definition and acceptance test |
| U05-P05 | Not verified | Not verified | Not verified | Not verified | Not verified | Original definition and acceptance test |
| U05-P06 | Not verified | Not verified | Not verified | Not verified | Not verified | Original definition and acceptance test |
| U05-P07 | Not verified | Not verified | Not verified | Not verified | Not verified | Original definition and acceptance test |

### Registration and reuse

- [U01](../src/factory/runtime/product_intake.py) and [U02](../src/factory/runtime/execution_plan.py) are authoritative local inputs. U03–U05 revalidate them. Keep the common [permission and commit boundary](../tools/destination_boundary.py); preserve target-specific package validators. Repeated runner source checks and job derivation are potential future shared helpers; do not change identity derivation for past jobs.
- [Native registration](../src/factory/quality/universal.py) accepts versioned planning descriptors for MAX RENDER, MAX PHYSICS ENGINE, MVE, MAX-SIM, MGR, MAX-ANIMATION, MAX-MOTION, MAX-CORE and MAX PLAY. All start PLANNED; no implicit invocation. Portal docs/architecture/max-shared-engine-architecture.md describes MAX-PHYSICS and MAX-RENDER roles. That is design evidence, not implementation equivalence. No historical engine recovery initiated.
- [MAX-SIM receipt verification](../src/factory/runtime/sim_distribution.py) is separate existing work. MAX PLAY and MGR runtime integrations are not verified. No MAX-native engine adapter or desktop manufacturing was implemented here.
- Static HTML is a bounded local recipe. Java, Swift and Objective-C are template-limited native candidates. Flutter, React/Vite, React Native, Unity, Unreal and other third-party families remain optional and unqualified here. No commercial engine is required by U06.
