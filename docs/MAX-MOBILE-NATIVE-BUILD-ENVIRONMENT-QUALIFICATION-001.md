<!-- coderabbit-ai-generated:v1 -->

# MAX-MOBILE-NATIVE-BUILD-ENVIRONMENT-QUALIFICATION-001

**PARTIAL — all three native package gates BLOCKED.** No approved SDK worker or native runtime was found. None of the three commands reached compilation. Artifact paths, hashes and executed toolchain fingerprints are absent by design. A source check is not a build.

Baseline 878bfb8bc8988ac60eebd1dc275235f3ba4f7ba2 on task/max-mobile-native-build-environment-qualification-001. The resulting revision and hashes are in mobile-integrated-worker-qualification.json. Four concurrent agents: env21 inspected routes, android21 and apple21 owned their respective host, driver and test files, and the coordinator owned custody, registry checks, evidence and this report. No additional workstream branches.

| WS | Scope | Verdict | Evidence |
|---|---|---|---|
| 1 | Android discovery | BLOCKED | CLI present; no approved Android build worker or reusable SDK found. |
| 2 | JDK and SDK | BLOCKED | No matched Java/Javac 17 or SDK 35. Private CLI runtime is not a JDK. |
| 3 | Build tools | BLOCKED | No AAPT2, D8, Android resources or zipalign. |
| 4 | Google Play | BLOCKED | CLI source checked; no executable bundletool or AAB. |
| 5 | Android Direct | BLOCKED | Independent binary link and alignment path stopped before compilation. |
| 6 | Android devices | BLOCKED | No ADB, emulator, KVM or approved attached device. |
| 7 | Apple discovery | BLOCKED | No macOS worker binding or Xcode installation. |
| 8 | Apple SDK | BLOCKED | No Apple Swift, SDK, lipo or vtool; compatibility unverified. |
| 9 | Apple packaging | BLOCKED | No unsigned device .app; no signed archive or IPA export. |
| 10 | Apple runtime | BLOCKED | No authorized device or simulator. An arm64 iPhoneOS executable cannot serve as simulator evidence. |
| 11 | Exporter hardening | PARTIAL | 20 tests passed locally; platform compilers and native UI remain untested. |
| 12 | Registry and custody | PARTIAL | Independent blocked attempts reconciled; no successful artifact, worker authentication or Governor receipt. |

## Discovery and ownership

Ubuntu 26.04.1 x86_64, Linux 6.18.67, Python 3.14.4, Node 24.21.0. The seven discovery files in the bundle give commands, exit status and exact requests. Inspected trusted tool paths, readable caches, repository runner configuration, workspace inputs, environment binding names, device interfaces and available service routes. Three private cache directories were inaccessible. Two stopped HTTP previews are not workers. No remote worker was invoked. No software download, installation command, provisioning, signing or account activation. The preinstalled Android CLI 1.0.16500706 automatically unpacked its embedded runtime cache and created preferences on the version query. No init or update was requested. CLI-private runtime metadata 25.0.4 and agent-device 0.21.20 do not supply an Android compiler or attached device.

- **Android worker owner:** provide an approved offline Linux worker with at least 1 GiB free, matched JDK 17 java/javac under /usr/bin or /usr/local/bin, release metadata, /opt/android-sdk/platforms/android-35/android.jar, /opt/android-sdk/build-tools/35.0.0 with AAPT2, D8, lib/d8.jar, SDK source.properties files and documented tool hashes. Gradle is unnecessary. Play needs /opt/bundletool/bundletool.jar 1.18.2. Direct needs zipalign. Return job logs, versions, inspection.json, independent inspection pin and unsigned bytes for each separate job.
- **Apple worker owner:** provide an approved stable /Applications/Xcode.app on macOS, record xcodebuild -version and set PROOF_WORLD_XCODE_BUILD to the independently approved build identifier. This pin is not itself approval. Require Xcode ≥14, Swift ≥5.7, iPhoneOS SDK ≥16 under that installation, JavaScriptCore, SwiftUI, CryptoKit, xcrun, lipo, vtool and codesign inspection. Return evidence.json, independent pin and unsigned ProofWorld.app. Signed archive and IPA require a separate authorized export and provisioning route. No IPA generator or distribution permission is inferred.
- **Device owners:** provide authorized development signing and a test device with launcher and diagnostics access. For Play test verified device splits; for Direct use separately built aligned APK. Verify signer and package identity before install. Require compatible System WebView. For iOS use a signed device build or a separate simulator build. Verify 7×7 board, south twice then east twice (rock blocks at 2,3), south twice and east three times to guide, help then greet (3 reputation), advance an hour, terminate, relaunch, compare saves and test corruption/recovery on disposable data. Capture OS, build digest, input, frames and diagnostics. No device or human assessment occurred.

## Changes and reproduction

The [Android driver](../products/proof-world/mobile/android/build.py) validates SDK metadata, fingerprints tools before and after processing, pins bundletool and normalizes intermediate ZIP metadata before AAB bundling or direct APK alignment. Direct resource tables must be stored. Compared flags against Google bundletool 1.18.2 [build-bundle](https://github.com/google/bundletool/blob/1.18.2/src/main/java/com/android/tools/build/bundletool/commands/BuildBundleCommand.java), [validate](https://github.com/google/bundletool/blob/1.18.2/src/main/java/com/android/tools/build/bundletool/commands/ValidateBundleCommand.java) and [dump](https://github.com/google/bundletool/blob/1.18.2/src/main/java/com/android/tools/build/bundletool/commands/DumpCommand.java) source. Static comparison only. [Android UI](../products/proof-world/mobile/android/MainActivity.java) handles invalid preferences and missing WebView.

The [Apple driver](../products/proof-world/mobile/ios/build.py) checks Xcode build, SDK location, version and device architecture, Mach-O header, minimum OS and plist bytes. It publishes evidence atomically. [Swift host](../products/proof-world/mobile/ios/ProofWorld.swift) retries engine initialization and avoids replacing unreadable protected data with a new save.

[Custody](../tools/mobile_custody.py) binds each observed worker label, environment digest, execution, plan, recipe, adapter, log, inspection, toolchain and artifact when present. A local observation is not a grant. Failed jobs are quarantined from acceptance, not deleted. The derivative registry preserves Web/PWA rows, rejects mixed destinations and keeps unsigned inspections separate from runtime and distribution. Future approval needs authenticated workers, fresh scoped authority and Governor-controlled acceptance.

Use the [previous kit](MAX-MOBILE-PLATFORM-COMPLETION-002.md) engine.js and source.json in /tmp/mob20a, source manifest SHA-256 17616ee0e98c0365dea3c6648907a830201e7c761955cd15aecfb52a2b0d3682. Restore the original /tmp/pwa15-3/input/source for custody tests. Run from repository root with fresh private job paths. On a Mac use canonical /private/tmp paths. The first three commands each exited 1 with BLOCKED, the rest exited 0.

```sh
PYTHONPATH=src python3 products/proof-world/mobile/android/build.py google-play /tmp/mob20a/engine.js 01016dfa06bf0f01b81bcd31dc91fe9ef29bd20961d111d82f9f58fc5c47828a /tmp/mob21-google-play > /tmp/google-play21.log 2>&1
PYTHONPATH=src python3 products/proof-world/mobile/android/build.py android-direct /tmp/mob20a/engine.js 01016dfa06bf0f01b81bcd31dc91fe9ef29bd20961d111d82f9f58fc5c47828a /tmp/mob21-android-direct > /tmp/android-direct21.log 2>&1
PYTHONPATH=src python3 products/proof-world/mobile/ios/build.py /tmp/mob20a/engine.js 01016dfa06bf0f01b81bcd31dc91fe9ef29bd20961d111d82f9f58fc5c47828a /tmp/mob21-ios-app-store > /tmp/ios-app-store21.log 2>&1
PYTHONPATH=src:tests python3 -m unittest -v test_mobile_android test_mobile_ios > /tmp/hosts21.log 2>&1
PROOF_WORLD_SOURCE=/tmp/pwa15-3/input/source PYTHONPATH=src:tests python3 -m unittest -v test_mobile_custody > /tmp/cust21.log 2>&1
PYTHONPATH=src python3 -m tools.native_workers > /tmp/inventory21.json
```

Current checks: Android 4, Apple 8, custody 8; 20 passed, zero failures/skips. Retained model 3 and worker 54 results excluded. Verified nine predecessor worker files, worker archive and six prior artifact/evidence pins. No full Factory, Portal, browser rerun, native compile, package reproducibility or physical tests. No rebuild of qualified Web/PWA.

```yaml
enabled: false
environment: nonproduction
max_spend_usd: 0
external_distribution: false
```

No grants, external dispatch, spending, deployment, publication, push, merge or release.
