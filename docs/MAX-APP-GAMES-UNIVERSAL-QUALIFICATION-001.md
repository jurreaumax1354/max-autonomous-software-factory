<!-- coderabbit-ai-generated:v1 -->

# MAX-APP-GAMES-UNIVERSAL-QUALIFICATION-001

**PARTIAL · local evidence framework tested.** [Standard and operator instructions](u06-qualification-standard.md) · [U01–U05 coverage, adapter classification and premium gaps](u06-coverage.md)

Factory baseline 6fe0425a3a9c20ea7418e304e00cb8d2bcfc9e08; inspected Portal 7205d487557dbe105c9640faceef37fdbd2e88aa. Ubuntu 26.04.1 x86_64, Python 3.14.4. U06 adds a synthetic manufacturing evidence record, not a new execution or authorization service.

## Results

Five destination attempts across three synthetic source families, not one portable product. The task outputs u06-index.json and u06-evidence.tar.gz include pins, source fixtures, plans, job evidence and the two browser repeats. A bundled pin is a reproducibility example, not independent production custody.

| Destination | Observed result | Artifact SHA-256 or dependency |
|---|---|---|
| Web | Local Chromium launch, responsive smoke and counter interaction | d55ad8249526d0767540e3bdebc80db363042920d76866f9ec01888c5bc18687 |
| PWA | Separate local smoke, installation offer, offline and update recovery | 352154e4a467b4efa6b190c5e562316101bc114297a44a607b880cbb840c4691 |
| Google Play | QUARANTINE, no AAB | JDK, Android SDK, bundletool and jarsigner |
| Android Direct | QUARANTINE, no APK | JDK, Android SDK, zipalign and apksigner |
| Apple | QUARANTINE, no archive | Approved macOS, Xcode, Swift compiler, asset and signing tools, iPhoneOS SDK |

The two static outputs each matched their corresponding second build in a fresh workspace. No general reproducibility guarantee. No PWA installation, native launch, human playtesting, delivery, signing or full platform qualification established. A content digest or local Gate A is insufficient for downstream clearance.

## Verification and acceptance limits

Run the following separately with NAME set to universal_qualification, web_production, android_production and ios_production. Use the [U03 preview procedure](u03-web-operator.md) on the private synthetic loopback fixture only.

```bash
FACTORY_U03_PREVIEW=1 PYTHONPATH=src python3 -m unittest discover -s tests -p "test_${NAME}.py" -v
```

- [U06](../tests/test_universal_qualification.py): 12 passed. Includes separate artifact and manifest corruption, source and lock mutation, cancellation, missing records, replay, destination isolation, review scope, conflicting dependencies, privacy and signing checks. Host-blocker unit tests use controlled missing paths; destination run used actual probes.
- [U03](../tests/test_web_production.py): 12 passed including real shared Chromium, revocation, interrupted acceptance and offline behavior. [U04](../tests/test_android_production.py): 13 passed, one SDK skip. [U05](../tests/test_ios_production.py): 18 passed, one Xcode skip. **55 passed, 2 skipped, zero failures.** Unchanged U01 and U02 results (19 and 18) reused, excluded from fresh counts.
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:c8d5c400a08fe9490003bc2fcd2ba85ad5d874b6a6e253713892ebf078e8c1cb -->

- Criteria 1–3, 9–11 and 14–20 demonstrated within the local scope; 4–8 are bounded to observed inventory, supported dependency formats, configurable gates and budgets. No missing measurement receives a pass. Criteria 12–13 distinguish runtime and human playability; native execution, positive human evidence and destination certification remain unverified. The subsequent U07 directive resolves the seven definitions; see the [corrected coverage matrix](u06-coverage.md).

<!-- /coderabbit-ai-generated:v1 -->

## Owner and dependency register

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:079bab66e82b910644d4e1ed2f270a3ebb4bb8b18128945da05f618b359eef7f -->

1. MAX-STANDARDS, product and QA owners: supply current policy checks, profile thresholds, human observations, lab results, declarations and license decisions. No legal conclusions from automated inventory.

<!-- /coderabbit-ai-generated:v1 -->
2. MAX-BRIDGE and environment owners: qualify [Android](u04-execution-report.md) and [iOS](u05-execution-report.md) toolchains, device installation, upgrade and runtime evidence. Desktop remains future work.
3. MII owns execution coordination; [existing seam](u03-mii-factory-contract.md) remains local. Portal max-core/runtime/index.ts Scheduler.schedule/advance is in memory; max-core/docs/RuntimeSlice.md excludes scheduler jobs from restore. No approved MII worker binding, cancellation lease or persistent checkpoint service identified. MAX-CORE remains shared infrastructure.
4. Factory owns acceptance and independent record reconciliation. Governor retains authorization. [Local atomic acceptance](atomic-authorization-acceptance-001.md) unchanged; distributed freshness remains PARTIAL pending Governor and custody conditional commit or authoritative receipt. No change to disabled nonproduction settings.
5. Next U07: aggregate only independently reconciled outputs and report all missing destinations. Require external pins, profile evidence and exact authorization; no partial roll-up into distribution readiness.
