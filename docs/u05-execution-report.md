<!-- coderabbit-ai-generated:v1 -->

# MAX-APP-GAMES-APPLE-IOS-PRODUCTION-001

**PARTIAL · Apple manufacturing BLOCKED.** Factory baseline ebf50a381a04a72f469b3401636c74c861e509c4. See [operator, security and compatibility guide](u05-ios-operator.md) and [synthetic runner](../tools/ios_production.py).

## Observed evidence

Ubuntu 26.04.1 Linux x86_64, Python 3.14.4. No Xcode application, xcrun, xcodebuild, iPhoneOS SDK, Swift, clang, actool, codesign, simctl, CoreSimulator, Flutter or CocoaPods found on the inspected paths. No account or key access. Simulator and physical device both NOT VERIFIED.

One U01 Swift fixture produced U02 execution-plan/v1 bb3be517429d70a023ee08331502df0284f500c7c3dd04fc0f794a294b523f4e. Synthetic job synthetic-9fc75c4e27eee91436f2472394bf76f1 verified org.example.fixture 1.0.0 (1) and icon SHA-256 79238174f0b3e2441720c46339b8cce2c8be2c19a1507831e726b51b8bbe3b82. The command exited 1 at preparation. No compilation, archive, package digest, signature, delivery manifest or Gate A approval. Reconciliation: UNACCEPTED. See u05-results.json and u05-blocker-evidence.tar.gz in task outputs.

| Criteria | Evidence and limit |
|---|---|
| 1–4 | PASS for local intake, pin, detection and host probes |
| 5–6 | PARTIAL: fixed native recipes and Xcode command implemented, execution unverified |
| 7–9 | BLOCKED for actual archive, export and artifact integrity. Structure-only test exercised synthetic plist, binary marker, corruption and ZIP round trip |
| 10–11 | PASS for policy and fixture metadata checks only. Actual signature state unverified |
| 12 | BLOCKED: no accepted delivery |
| 13–15 | Local failure evidence, parallel input barrier, authorization revocation and injected archive timeout/export failure passed. No Mac restart or successful native recovery proof |
| 16–19 | Existing [authorization and commit boundary](../tools/destination_boundary.py) retained. No native success path exercised. Disabled profile unchanged |

## Tests

PYTHONPATH=src python3 -m unittest discover -s tests -p test_ios_production.py -v: 18 passed, 1 real Xcode test skipped. First React Native fixture lacked a lock and was rejected by U01; corrected fixture passed the expected blocked-family check. Planner regressions: test_engine_discovery 18, test_web_production 12 including shared Chromium, test_android_production 13 passed plus 1 installed-SDK test skipped. Total 61 passes, 2 skips, 0 remaining failures. Unchanged intake and unrelated Factory results carried forward, not rerun.

## Integration and dependency register

- Portal 7205d487557dbe105c9640faceef37fdbd2e88aa: max-core/adapters/ios/index.ts createIOSAdapter wraps host capabilities. No Apple manufacturing interface established. apps/selene_wanderer/ios/Runner.xcodeproj/project.pbxproj has shell phases outside the recipe. MAX-BRIDGE retains platform responsibility.
- MII: no approved worker implementation or binding found in accessible checkouts. Portal max-core/runtime/index.ts Scheduler.schedule/advance is in memory; max-core/docs/RuntimeSlice.md excludes scheduler jobs from restore. Reuse [U03 local coordination](u03-mii-factory-contract.md) for parallel icon and metadata checks, then U02 dependencies, exclusive job directory, audit checkpoints and [atomic acceptance](atomic-authorization-acceptance-001.md). MII owners still owe worker instantiation, durable leases/checkpoints, cancellation, recovery and attributed execution evidence.
- Governor retains authority. Local synthetic transactional acceptance remains qualified; distributed freshness remains PARTIAL pending conditional commit or authoritative Governor/custody receipt. Neither Gate B-SIM nor Gate B-EXT is authorized by archive validation.
- Next: qualify native Swift and Objective-C archive commands on a prepared offline Mac. Verify scheme, SDK, compiler, unsigned diagnostic, resources, independent hashes, replay and interrupted recovery. Then separately qualify simulator, device, privacy and signing/export policy; signed App Store export is not implemented in v1.
