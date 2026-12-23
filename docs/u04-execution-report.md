<!-- coderabbit-ai-generated:v1 -->

# MAX-APP-GAMES-ANDROID-DUAL-PRODUCTION-001

**PARTIAL — both builds BLOCKED.** Baseline Factory 9d79423c5fe6089e2a0542800db483e3c8d220a1, Portal 7205d487557dbe105c9640faceef37fdbd2e88aa. [Operator, engine and signing guide](u04-android-operator.md).

## Evidence and limitations

U01 registered one synthetic Java activity; U02 Android profile pinned execution plan f198c5aafc5db131d776096f403d835f9d7fab7e6bf298c9d0c05ffd2c6f35dd. Local dual command exited 1 as required. The blocker archive contains input, request, records, plan, audits and results only.

| Destination | Job | Status |
|---|---|---|
| Google Play | synthetic-3c327172f26129980d906ebb49226718 | UNACCEPTED; bundletool.jar and jarsigner missing in addition to shared blockers |
| Android Direct | synthetic-917925d061390e00c2f5e770c49461bd | UNACCEPTED; apksigner and zipalign missing in addition to shared blockers |

Shared blockers: no java, javac, keytool, android.jar, aapt2 or d8 in the supported host profile. Android CLI and agent-device launchers are present; neither provides an installed application toolchain. No Gradle, Flutter, adb, local emulator or /dev/kvm found. No signing state, package digest, delivery manifest, install or upgrade proof exists for either job. The SDK command sequence, successful cross-branch acceptance and native package validation remain unqualified.

## Integration and recovery

Portal max-core/adapters/android/index.ts createAndroidAdapter supplies host capabilities, not build tooling. MAX-BRIDGE package integration is local only. No approved MII worker, checkpoint persistence or cancellation binding surfaced. Reuse the [U03 coordination seam](u03-mii-factory-contract.md) with two independent tasks over one verified input. Each job records its own inventory permission and dependency checkpoints, exclusive directory, authorization and recovery audit. [Shared boundary](../tools/destination_boundary.py) extracted from Web production; Governor provider contract and atomic acceptance implementation unchanged. Distributed freshness remains PARTIAL pending Governor/custody conditional commit or authoritative receipt.

## Validation

Run PYTHONPATH=src python3 -m unittest discover -s tests -p test_android_production.py -v. Thirteen offline tests passed; one installed-SDK dual success test explicitly skipped. Negative fixtures use malformed ZIPs and metadata samples, not claimed Android builds. Interruption is injected before compiler success. Parallel barrier tests demonstrate unaffected sibling diagnosis, distinct workspaces and replay refusal, not a successful Android sibling. Eighteen U02 and twelve U03 regressions passed including Chromium, postcommit recovery and revocation. Existing U01 and unrelated Factory results carried forward.

## Dependency register

- Environment owner: provide a prequalified offline Linux worker meeting the exact SDK paths, JDK and independent bundletool requirements. Verify provenance before use.
- Factory and MAX-BRIDGE: exercise both command paths with real SDK tools, target-specific failure injection, exact package and signature verification, and replay the installed-SDK test. No default promotion.
- Product and QA owners: separately qualify Kotlin, Flutter, Unity or React Native dependencies and approve test devices and durable test-only upgrade signing where applicable.
- MII and Governor owners: supply the integration evidence above before operational use. Do not release or publish test packages.