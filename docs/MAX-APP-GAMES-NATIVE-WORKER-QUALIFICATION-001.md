<!-- coderabbit-ai-generated:v1 -->

# MAX Autonomous App & Games Factory · Native worker qualification 001

**PARTIAL. Authentic MAX-native five-way manufacturing BLOCKED before intake.** No owner-backed MAX project/export contract, approved mobile workers or delivery binding could be established. No native binary or new application package generated. Scope: the two local source checkouts, their Git logs, existing qualification artifacts and current worker. No claims about repositories outside that scope.

## Lineage and workstreams

Factory jurreaumax1354/max-autonomous-software-factory, initially clean. Direct parent links verified:

1. 7b8a588f477877bd6c0bb04fc233fd1dfd54651f — consolidated-export/v1 (U07 requested baseline).
2. d5996c521ff6943a9009981ca496d6020c9da9f6 — parallel branches and independent runtime/transfer review. This intervening commit was the starting checkout for the preceding package.
3. 932cc85614508443af0c0ef560a8e8b5287ca7ca — common-source preparation, starting HEAD here. Neither reset nor divergence.

| Workstream | Status | Evidence / owner of next dependency |
|---|---|---|
| WS01 lineage | PASS | Parent chain above. Existing U01–07 and common-source files preserved. |
| WS02 Android | BLOCKED | Factory Android worker owner: supply isolated approved offline image and versioned SDK inventory |
| WS03 Apple | BLOCKED | Apple worker owner: stable macOS/Xcode image, build ID, device SDK, privacy and export review |
| WS04 native | PARTIAL | MAX technology owners: provide reference project, licensed asset graph, build and runtime bindings |
| WS05 runtime | BLOCKED | MGR / MAX PLAY and QA owners: installation, runtime trace, device lab and human assessment |
| WS06 Bridge | BLOCKED | MAX-BRIDGE owner: governed artifact/receipt binding and adapter compatibility |
| WS07 MII | BLOCKED | MII owner: approved worker lease, checkpoint, cancellation and recovery interface |
| WS08 evidence | PARTIAL | Factory QA and custody: diagnostics and prior evidence checked; no native attempts to attest |
| WS09 common source | PARTIAL | Factory source adapters: bounded transformations independently rechecked. No new source format inferred |
| WS10 governance | PARTIAL | Governor and evidence custody: local acceptance preserved, remote conditional commit unresolved |

Owner labels denote accountable roles, not verified named appointees or approvals.

## Read-only operator procedure

[Worker assessment](../tools/native_workers.py) produces native-worker-readiness/v1 and SHA-256 over canonical Factory JSON. Exit zero means an assessment was produced. No dispatch, SDK bootstrap, imported scripts, account access, signing or connection. Use an independently retained pin, not one supplied by an untrusted product.

```sh
PYTHONPATH=src python3 -m tools.native_workers
PYTHONPATH=src python3 -m tools.native_workers --prior "$FIXTURE_ROOT" "$INDEX_SHA256"
PYTHONPATH=src python3 -m unittest discover -s tests -p test_native_workers.py -v
```

The optional prior root must contain input/, records/ and jobs/ from the same synthetic run. [Review](../tools/programme.py) rechecks the claimed job, input, evidence and artifacts. Reject changed or quarantined branches in this comparison. Its readback is separate from current host observations. Retain the assessment pin outside the worker. A matching digest proves consistency, not worker identity. No field in this report grants permission.

### Android independent requirements

Ubuntu 26.04.1 x86_64, disk threshold met. Android CLI and agent-device wrappers found, but no usable Java, SDK, Gradle, emulator or KVM. [U04](../src/factory/runtime/android_profile.py) requires Linux, consistent java/javac from JDK 17, /opt/android-sdk/platforms/android-35/android.jar and build-tools/35.0.0/{aapt2,d8}. The new check reads JDK release, AndroidVersion.ApiLevel and Pkg.Revision, rejects ambiguous metadata and distinguishes missing tools from presence without qualification. No Gradle wrapper is executed: direct SDK recipe, min API 24, target 35. Gradle and offline plugin locks are additional dependencies for any future Gradle recipe.

- **AAB:** bundletool.jar missing. Require base manifest, DEX, resources.pb and BundleConfig.pb; run bundle validation and compare dumped manifest identity.
- **APK:** zipalign missing. Require AndroidManifest.xml, resources.arsc and classes.dex; verify alignment and badging. Unsigned bytes cannot establish installability.
- [Independent package inspection](../src/factory/runtime/android_package.py) and [runner](../tools/android_production.py) distinguish candidates from accepted products. The common-source path stops unsigned; no test or production keys. keytool, jarsigner and apksigner absent. No application ID, compiled manifest, signing, install, store, provenance or repeatability claim for actual native outputs.

### Apple requirements

No /Applications/Xcode.app, macOS, Swift, Apple Clang, actool, codesign or iPhoneOS SDK detected. [U05 discovery](../src/factory/runtime/ios_profile.py) ranks numeric installation candidates against the deployment floor, excluding named prereleases. A numeric version cannot prove stability. The diagnostic selects **none** without release evidence; it does not redirect the pinned recipe. Require independently verified stable channel, build number, SDK compatibility, compiler/asset tools and owner-approved host. Never default to an RC.

The previous fixture targets iPhone 16.0 minimum OS with no external dependencies, empty entitlements and owner review pending. No privacy manifest or required-reason API clearance. Require project phase and dependency review, asset and bundle validation, actual [unsigned archive and inspection](../src/factory/runtime/ios_archive.py), two clean builds, normalized inventory comparison and a separate export decision. A zipped xcarchive is not a signed App Store submission.

For either worker, pin image and SDK/tool binaries, audit exact commands and exit codes, resolve offline dependencies/licenses, compare independent bytes and investigate differences. Require separate permission before installation or signing. No native build tests were possible here.

## MAX-native inventory

Portal: jurreaumax1354/max-portal @ 7205d487557dbe105c9640faceef37fdbd2e88aa. Paths below are relative to Portal. Classification applies to named technology in inspected source, not every product feature bearing a similar label.

| Capability | Classification | Actual evidence and limit |
|---|---|---|
| MAX RENDER | IMPLEMENTED_UNQUALIFIED | apps/marketplace/src/chess/RenderDesk.tsx and visuals/renderer.ts createBoardRenderer under the same chess directory: product-specific Three.js/software drawing. Not a verified shared MAX RENDER engine or exporter. |
| MAX PHYSICS ENGINE | PLANNED | services/api-gateway/src/modules/catalog.ts MAX-PHYSICS and docs/architecture/max-shared-engine-architecture.md roles only. Generic simulation step is not a physics engine. |
| MVE | NOT_FOUND | No attributable project schema or backend located beyond planning targets |
| MGR | NOT_FOUND | No attributable runtime launcher, packaging or device interface located |
| MAX-ANIMATION | NOT_FOUND | Chess visuals/moveAnimation.ts applyMoveFrame is scoped to chess; no verified standalone subsystem |
| MAX-MOTION | NOT_FOUND | No attributable shared motion interface; product interpolation does not establish one |
| MAX-CORE | IMPLEMENTED_EXECUTABLE | max-core/package.json v0.2.0 TypeScript; simulation/engine.ts SimulationModel and SimulationEngine.advanceOnce/verifyReplay under max-core. Same action replayed without advancing twice. Not an application exporter. |
| MAX-SIM | IMPLEMENTED_EXECUTABLE | apps/worker/src/max-sim-distribution.ts simulateDistribution denied missing permission, accepted a separate synthetic control and rejected the prior Web manifest. No live integration. |

In-process checks used Node 24 TypeScript transformation on the actual Portal source, resolving emitted JS imports to their TS inputs. No installed Portal Vitest, no full Portal build or suite. The MAX-SIM fixture expects the exact job/project/scaffold/sha256/target/version manifest and four-file package with Python sources and handoff file. The Web shape fails that contract before authorization. Do not rename artifacts to simulate compatibility. No signed receipt test in this run.

### Architecture and acceptance gates

- Native owners must provide an authenticated project schema/version, runtime and dependency pins, asset rights, initialization and state contracts, and reviewed export operations. [native-capability/v1](../src/factory/runtime/native_capability.py) only records planned matches. [common-source/v1](../src/factory/runtime/common_source.py) remains unchanged: counter/v1 is neither a MAX engine format nor universal product proof.
- Feed one verified intake and production-plan/v1 through execution-plan/v1. Require independent platform-project/v1 outputs: Android project/resources and manifest for separate AAB and APK recipes; reviewed Xcode project, entitlement and privacy declarations; Web runtime/assets; independently validated PWA manifest, worker, offline shell and updates. Bind transformations and inventories to the original source and per-job digest. No external engine is mandatory.
- Factory owns eligibility, manufacturing and acceptance. [MII inspection](u03-mii-factory-contract.md): max-core/runtime/index.ts Scheduler.schedule/advance is local; no durable MII worker API verified. Preserve existing [coordination](../tools/consolidated_export.py). MAX-BRIDGE owns platform profiles, transport and receipts; max-core/adapters/registry.ts and hosts.ts provide host metadata and capabilities, not package distribution. An approved handoff must bind job, target, release, worker evidence, manifest and artifact hashes, exact scope, status, retry identity and attributable receipt to [DistributionScope](../src/factory/runtime/distribution.py). Reconcile uncertain outcomes before retry. No AUTH-4 or transport here.
- [Runtime review](../src/factory/quality/programme.py) separates installation, launch, rendering, input, state, audio, persistence, updates, diagnostics and performance. Physical, simulator and browser evidence are distinct. Native initialization, physics, animation, motion, audio, persistence, installation, compatibility, launch and human gameplay are NOT VERIFIED. No MGR or MAX PLAY inference.
- [U06 mapping](u06-coverage.md): P01/UQ-01 current host and pins; P02/UQ-02 separate branch gates; P03/UQ-03 prepared inventory and prior SBOM, licenses unverified; P04/UQ-04 Factory-wide budgets, no native performance/playability proof; P05/UQ-05 declaration inventory only; P06/UQ-06 pinned reconciliation, no remote restart guarantee; P07/UQ-07 five prior qualification hashes, no native acceptance. [Governor provider](../src/factory/runtime/authorization.py) and [local acceptance](../src/factory/runtime/acceptance.py) unchanged. Revocation between remote refresh and local commit still requires conditional commit or authoritative acceptance receipt.

## Verification and acceptance

[Five new tests](../tests/test_native_workers.py) passed: independent tool requirements, invalid metadata, unverified Xcode, registry tampering and index substitution. No new test failures. Reused [117 previous passes](MAX-APP-GAMES-COMMON-SOURCE-NATIVE-QUALIFICATION-001.md) against unchanged source, test and configuration inputs. Two installed-worker tests still blocked; no new Chromium run. The Node checks above and archive validation are separate from the unittest count.

Reconciled previous synthetic Point Counter only: one intake 0159dfa38d161c963c833d3db23d204406acd63348ba4cfa69e21e7f5508cab2, one plan 7f1413ab22bb853324ccc9fe6dd5b720ac3e9181f8f2540a793ed0d6d41cf352, five distinct jobs. Index 25ef5f104187eed95b5a1125951e26c4152707c79eb355ff659c8ae27b5f1a36; reproduced review 498d6c7b0fb01915ebf0f0019b0149ad17d2ae1b7d4be0c51f66de9b0df1f295. Independently rehashed common-evidence.tar.gz (797ff727d94cd065c04d2da94bdc9d6a4afab622ed58a1732e2ee05a244353ba), all five prepared inventories, qualification records and two manifest/package pairs. Prior verdict PARTIAL. Web site.zip fccfa81a658ea154d2a6753e8e6fbbc21c9399b8ef935ed35012be75ac574739; PWA site.zip 09cd62a968d3096e37892cf5ea7e66edbca337320b10396b9dc7da22363d9d27. All native artifact digests absent.

| Criterion | Result |
|---|---|
| 1 Lineage | PASS |
| 2 Android readiness assessment | PASS assessment; worker unavailable |
| 3 Play AAB | BLOCKED |
| 4 Direct APK | BLOCKED |
| 5 Apple readiness assessment | PASS assessment; worker unavailable |
| 6 Apple compilation/archive | BLOCKED |
| 7 Native inspection | PASS within available checkouts |
| 8 Native product export | BLOCKED; no verified source/exporter |
| 9 MAX runtime | BLOCKED |
| 10 Bridge | BLOCKED |
| 11 MII | BLOCKED |
| 12 Transformation integrity | PASS for prior synthetic fixture |
| 13 UQ/P reconciliation | PASS mapping, native evidence missing |
| 14 Consolidated evidence | PARTIAL: prior synthetic verified; authentic run blocked |
| 15 Existing tests retained | PASS |
| 16 Governance | PASS: disabled, nonproduction, zero spend, external distribution false |

Next critical dependency: native technology owners supply a real versioned reference project and reviewed export entry points. In parallel, worker owners supply approved offline environments. Neither dependency substitutes for the other. No platform activation, installation, credentials, grants, production changes, external transfer or publication.