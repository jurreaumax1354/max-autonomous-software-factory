<!-- coderabbit-ai-generated:v1 -->

# U04 · Android synthetic operator guide

## Prerequisites and compatibility

The [U04 registry](../src/factory/runtime/android_profile.py) is opt-in via [execution-plan/v1](../src/factory/runtime/execution_plan.py) --android. It does not promote or modify the default U02 candidate or U03 Chromium versions. Use the reviewed synthetic fixture in [tests](../tests/test_android_production.py). The existing U01 export rules, source checkpoint and immutable request still apply. A plan or label is never execution authority.

| Family | Detection | Local production limit |
|---|---|---|
| Android Java | Manifest, Java activity and app/build.gradle | Only android-native-fixture/v1. Exact four files, declarative Gradle subset, one resource, no plugins executed. Direct SDK recipe, no Gradle installation needed. |
| Kotlin | .kt and Android markers | No approved compiler or runtime closure. Blocked. |
| Flutter | pubspec and Dart entry | Portal apps/selene_wanderer/android uses Flutter SDK variables and Gradle plugin. SDK, plugins and lock closure unverified. |
| React Native | Explicit npm dependency with U01 root and lock | No reviewed runtime, native dependency or JavaScript bundle recipe. |
| Unity | ProjectSettings/ProjectVersion.txt and recognized source | Android editor/export dependencies unverified. |
| Custom or conflicting | No automatic match | Register a reviewed recipe and update catalog pin before use. |

Detection, declaration, source checks, recipe resolution, tool presence, actual compilation, validation and export are distinct. Tool paths alone cannot prove compatibility. Approved recipe expects Linux, JDK 17 binaries under /usr/local/bin or /usr/bin, /opt/android-sdk/platforms/android-35/android.jar and /opt/android-sdk/build-tools/35.0.0/{aapt2,d8,apksigner,zipalign}. The SDK version is a fixture constraint, not a store-policy statement. Confirm trusted versions and provenance independently. Do not provision from the worker.

## One input

Use the input and request in the U04 blocker evidence archive or generate them from NATIVE and REQUEST in the test file. Use absolute paths, a private existing empty jobs directory, and disjoint read-only source, records and output paths. The operator must control code, workspace parent, SDK and PATH roots. Do not use customer sources or credentials. From Factory root:

```sh
PYTHONPATH=src python3 -m factory.runtime.product_intake /trusted/records --source /trusted/input --request /trusted/request.json
PYTHONPATH=src python3 -m factory.runtime.execution_plan /trusted/records android-demo "$CHECKPOINT" /trusted/input --android > /trusted/plan.json
PYTHONPATH=src python3 -m tools.android_production /trusted/records android-demo "$CHECKPOINT" /trusted/input /trusted/plan.json /trusted/jobs --synthetic
PYTHONPATH=src python3 -m factory.runtime.acceptance "/trusted/jobs/$JOB"
```

Retain the original audit_sha256 as CHECKPOINT. The [runner](../tools/android_production.py) recomputes the plan, compares the inventory, and runs only requested branches. A nonzero exit may include an independently successful sibling; inspect results and reconcile each job separately. Never infer completion from an orphan file. Preserve attempts and independently checkpoint reports. Require a new authorized root for recovery.

## Google Play operator

Select google-play. Require JDK jarsigner and /opt/bundletool/bundletool.jar. The [adapter](../src/factory/runtime/android_package.py) compiles Java without annotation processors, uses D8 and AAPT2 proto resources, then constructs the base module and invokes bundletool build-bundle. Require test signature verification, BundleConfig.pb, base manifest, resources and DEX, bundletool validate and dump manifest matching application ID, version code and version name. product.aab is a test candidate only. Store upload keys, listing, disclosures, policy, split/device and submission validation remain separate.

## Android Direct operator

Select android-direct. Require zipalign and apksigner. Use binary resource linking and root classes.dex. Verify alignment, expected ZIP members, DEX header, signer certificate and AAPT2 badging. product.apk cannot substitute for the bundle. Before installability qualification require an authorized clean device or emulator, package manager install, application launch and runtime evidence. Upgrade requires an earlier installed version, higher code, same identity, compatible signer lineage and retained user state. Disposable per-run identities do not provide that lineage. This runner never installs.

## Signing and security

Only disposable test signing is selectable. Unsigned is intermediate. Debug-signed, production-signed and unknown requests are refused. Imported Gradle and signing configuration are never run. The native profile pins app ID, SDK, manifest and label grammar; it does not validate arbitrary Java semantics. Use only the reviewed synthetic activity. The packager runs fixed tools with bounded timeouts and a reduced environment, suppresses raw command output, creates a temporary PKCS12 for the target and passes a random secret via the individual tool environment. Do not export working directories. After interruption quarantine the private root including possible orphan key material; securely dispose of it according to host policy. No test signer was created on the blocked host.

Gate A covers the local package scope only, after fresh permission and [atomic acceptance](atomic-authorization-acceptance-001.md). Signed byte digests may vary by attempt; verify against the exact manifest. No operational clearance, store readiness, AUTH-3 or AUTH-4 follows.