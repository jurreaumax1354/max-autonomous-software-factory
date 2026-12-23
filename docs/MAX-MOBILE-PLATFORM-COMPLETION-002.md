<!-- coderabbit-ai-generated:v1 -->

# MAX-MOBILE-PLATFORM-COMPLETION-002

**PARTIAL — zero of three mobile destinations qualified.** Source export is executable. Native compilation, device operation and acceptance are blocked. No mobile binary exists. The downloadable source kit is not an application package.

Parent 062025236d46c33437eff4ffc0d77bdcf93e5c8f, task/max-factory-authenticated-worker-integration-001. See mobile-completion-002.json for the resulting commit and file inventory. Four agents ran concurrently (limit four): discovery02 owned discovery, android02 Android sources and tests, ios02 Apple sources and tests; coordinator owned the common ABI, custody, reconciliation and verification. One checkout and no merge.

Local heads, reflogs, unreachable commits, the advertised origin ref and 13 bundle head lists did not yield task/max-mobile-platform-completion-001. An owner-provided commit or archive is needed to reconcile that work. The approved workspace contains Factory and Portal history, the Planetary archive and an unrelated Flutter product. See mobile-discovery-002.json for queries and limitations. No alternate approved remote worker binding was identified.

| WS | Boundary | Verdict | Evidence or gap |
|---|---|---|---|
| 1 | Recovery | PARTIAL | Prior mobile branch unavailable. Reused reviewed Proof World and Factory SDK internals. |
| 2 | Source compilation | PARTIAL | Pinned model linked twice; differential Node tests passed. No platform compilation. |
| 3 | Android foundation | PARTIAL | Native activity, resources, application ID, engine integrity and offline SDK recipe implemented. |
| 4 | Play AAB | BLOCKED | Missing JDK, Android platform, tools and bundletool. |
| 5 | Bundle qualification | BLOCKED | No bundle, manifest dump, split generation or device evidence. |
| 6 | Direct APK | BLOCKED | Independent binary resource link and APK route require JDK, SDK and zipalign. |
| 7 | APK qualification | BLOCKED | No alignment, installation or launch evidence. |
| 8 | iOS host | PARTIAL | SwiftUI, JavaScriptCore, local saves and unsigned device build recipe implemented. |
| 9 | Apple packaging | BLOCKED | No macOS/Xcode or device SDK. No app, archive or IPA. |
| 10 | Apple qualification | BLOCKED | No device installation, permission review or persistence test. |
| 11 | MAX PLAY | PARTIAL | Model behavior verified; no MAX PLAY binding, native UI runtime or human playtest. |
| 12 | Signing/provenance | PARTIAL | Local identity and inputs pinned. No keys, signing, provisioning or release rights. |
| 13 | MAX-BRIDGE | PARTIAL | Three separate non-dispatchable reservations. No artifact-backed handoff or delivery. |
| 14 | Governor/custody | PARTIAL | Independent source and recipe records; no current worker grant or authoritative acceptance. |
| 15 | Regression | PASS | 15 new local checks passed; retained worker and artifact identities verified. |

## Reproduction

From Factory root with Python 3.14.4 and Node 24.21.0, use the two verified original source directories from pwa-evidence.zip (SHA-256 7743c0e3e11d1b9b299cfd787c672ab9ff5b885545d0ff2e7ae95229c1b08129). Use fresh private output paths. The last three commands are **blocked preflights** on this Ubuntu 26.04 host. On an approved worker supply the same digest and replace the job directory with a new absolute private path (canonical /private/... on macOS).

```sh
PYTHONPATH=src python3 -m tools.proof_world_mobile /tmp/pwa15-3/input/source /tmp/mob20a
PYTHONPATH=src python3 -m tools.proof_world_mobile /tmp/pwa15-4/input/source /tmp/mob20b
node tests/test_mobile_model.mjs /tmp/pwa15-3/input/source /tmp/mob20a/engine.js > /tmp/model20.log 2>&1
PYTHONPATH=src:tests python3 -m unittest -v test_mobile_android test_mobile_ios > /tmp/hosts20.log 2>&1
PROOF_WORLD_SOURCE=/tmp/pwa15-3/input/source PYTHONPATH=src:tests python3 -m unittest -v test_mobile_custody > /tmp/cust20.log 2>&1
PYTHONPATH=src python3 -m tools.native_workers > "$WORKSPACE_ROOT/output/mobile-workers-002.json"
PYTHONPATH=src python3 products/proof-world/mobile/android/build.py google-play /tmp/mob20a/engine.js 01016dfa06bf0f01b81bcd31dc91fe9ef29bd20961d111d82f9f58fc5c47828a /tmp/mob20-google-play > /tmp/google-play20.log 2>&1
PYTHONPATH=src python3 products/proof-world/mobile/android/build.py android-direct /tmp/mob20a/engine.js 01016dfa06bf0f01b81bcd31dc91fe9ef29bd20961d111d82f9f58fc5c47828a /tmp/mob20-android-direct > /tmp/android-direct20.log 2>&1
PYTHONPATH=src python3 products/proof-world/mobile/ios/build.py /tmp/mob20a/engine.js 01016dfa06bf0f01b81bcd31dc91fe9ef29bd20961d111d82f9f58fc5c47828a /tmp/mob20-ios-app-store > /tmp/ios-app-store20.log 2>&1
```

The [linker](../tools/proof_world_mobile.py) verifies the entire original first-party closure before transforming the four required modules. It removes imports and exports only for this exact reviewed tree, replacing browser persistence and DOM entry with a [synchronous native host interface](../products/proof-world/mobile/host.js). No arbitrary JS package support. MAX-CORE state, simulation and physics originate at Portal 7205d487557dbe105c9640faceef37fdbd2e88aa. U01 source SHA-256 612eb8627ff6f778a10777f40ca35dccf279c8a0a263fe0bc2fd97f45bfb4ad7. Both outputs match: engine.js 01016dfa06bf0f01b81bcd31dc91fe9ef29bd20961d111d82f9f58fc5c47828a and source.json 17616ee0e98c0365dea3c6648907a830201e7c761955cd15aecfb52a2b0d3682. Reproducibility covers these inputs only.

[Model tests](../tests/test_mobile_model.mjs) compare state, projection, obstacle behavior, guide response, reputation and simulated time to the original after each action. Independent JS contexts restore a serialized save and cap elapsed time at 168 hours. This tests neither native storage nor the OS UI. Each host owns its own SHA-256 protected save envelope; no browser-save migration. Local ID org.maxfactory.proofworld 1.0.0 build 1 is a proposed private development identity, not a registered store identifier.

## Worker-owner requests

- **Android:** approved offline JDK 17, /opt/android-sdk/platforms/android-35/android.jar, build-tools/35.0.0 (D8 and AAPT2), updated System WebView with modern JavaScript, ADB and approved test device. [Java activity](../products/proof-world/mobile/android/MainActivity.java) uses native controls and a network-disabled JavaScript evaluator. [Build driver](../products/proof-world/mobile/android/build.py) reuses U04 compile and validation without changing fixture eligibility. No Gradle dependency. For Play supply /opt/bundletool/bundletool.jar, verify proto base, DEX, asset, identity, bundletool validate/dump, then generate device splits and install through approved test signing. For Direct supply zipalign, verify binary resources, DEX, packaged engine, alignment and badging, then authorized apksigner verification and install. No cross-destination substitution.
- **Apple:** approved stable /Applications/Xcode.app with xcrun, Swift, iPhoneOS SDK, vtool, lipo and codesign inspection. [SwiftUI host](../products/proof-world/mobile/ios/ProofWorld.swift) uses JavaScriptCore and CryptoKit. [Build driver](../products/proof-world/mobile/ios/build.py) targets arm64 iOS 16+, checks unsigned status, platform, plist and member hashes. This is a direct unsigned .app route; archive/export, assets, privacy and entitlements review, team provisioning and signed IPA remain outstanding. No simulator or device.
- **Release and MAX PLAY:** do not install unsigned intermediates. Obtain independent development identity approval and device access. Verify cold launch, controls, collision, guide, clock, save/relaunch, corrupted save handling, permission inventory, diagnostics, and offline operation per destination. Record device/OS, signer, package digest and evidence. Human usability and playability require separate sessions. Production identity, update lineage, destination rights and publication authority remain with owners.

## Acceptance and custody

[Custody](../tools/mobile_custody.py) binds each reservation to a pinned source plan and independent host, recipe and destination hashes. A future trusted inspection requires an independently retained inspection digest; Android uses ZIP SHA-256 and iOS a canonical file inventory digest. Neither inspection nor local model verification grants authorization. Missing artifacts and grants stay null. These records cannot enter the Web/PWA-only BRIDGE issuer or reuse its grants. Extend [authenticated worker review](MAX-FACTORY-AUTHENTICATED-WORKER-INTEGRATION-001.md) only with an approved mobile binding, current actor/assignment/lease, pre-entry check, cancellation fencing and Governor-authoritative commit over actual inspection and qualification. No production worker callback.

Three model checks, two Android source tests, five Apple negative tests and five custody checks passed. All three SDK preflights exited 1. Prior 54 authenticated worker checks retained, not counted again. Prior mobile SDK tests skipped for missing toolchains remain blocked. No full Factory, Portal, browser, signed or device suite rerun. No Web or PWA rebuild. Six historical evidence pins and nine worker files verified.

```yaml
enabled: false
environment: nonproduction
max_spend_usd: 0
external_distribution: false
```

No installation, provisioning, signing, spending, live grants, external dispatch, publication, deployment, push, merge or release.
