<!-- coderabbit-ai-generated:v1 -->

# MAX Autonomous App & Games Factory · parallel construction 001

## Phase A · shared contract register

Base 21d5fffc56f884dd74a5a50d0bdfdf06c4fcfab8 → integrated U07 7b8a588f477877bd6c0bb04fc233fd1dfd54651f. This register governs local synthetic integration. Embedded entities inherit the indicated parent version; these are not new wire formats. Required inputs follow the colon; optional observations follow “?”. Each producer alone creates its record. Consumers reject incompatible versions; extensions must preserve old reads and require new pins. SHA-256 covers original bytes or Factory canonical JSON. Keep trusted pins outside workspaces. Never edit a committed record; changed inputs require replanning. Missing optional proof never passes a check.

| Entity / version | Producer: required inputs → output | Checkpoint / failure |
|---|---|---|
| Product identity / product-intake/v1 | customer via WS01: owner, project, product ID, type, version, repository → staff identity | reject collisions |
| Intake / product-intake/v1 | WS01: identity, file inventory, rights, targets → intake ID, audit hash ? revision | reconcile store or reject |
| Production plan / production-plan/v1 | WS01: intake, scope → job, destinations, requirements | compare plan digest |
| Engine / execution-plan/v1 | WS01: source observations → engine ? version | unknown blocks recipe |
| Adapter / execution-plan/v1 | WS03: catalog digest, target → descriptor ? recipe | recompute discovery; no substitution |
| Execution job / consolidated-export/v1 | WS01: execution-plan/v1 hash, required targets ? optional targets → claim | exclusive per execution digest; uncertain stays isolated |
| Branch / consolidated-export/v1 | WS03: execution hash + target → job, workspace ? package | isolate failures; wait for prerequisites |
| Artifact manifest / consolidated-export/v1 | WS03: accepted bytes, inventory → manifest hash | verify per branch or quarantine |
| Qualification / manufacturing-evidence/v1 | WS04: job, environment, checks → pinned outcome ? runtime | rebuild from records on restart |
| Acceptance / manufacturing-evidence/v1 | WS08: authorized result, artifact → transaction ? manifest | reconcile local fence; never infer from files |
| Authorization / manufacturing-evidence/v1 | Governor via provider: scoped action → decision ID, allowed, reason ? evidence | refresh or deny; synthetic only here |
| Consolidated result / consolidated-export/v1 | WS01: job hash, branch pins → index and verdict | write once, reread with independent index pin |
| Delivery / factory-review/v1 | WS06: verified index, branch → blocked readiness ? DistributionScope | repeatable read only; no receipt, no AUTH-4, no delivery |

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:7bf477b78c8657f278a17cf2c83c3c18428bc1f2aa2ec4656e6d44076e2b230d -->

## Integrated programme · PARTIAL

Repository: jurreaumax1354/max-autonomous-software-factory. This is the Autonomous App & Games Factory. MAX-GAMES, MAX-APPS and other authorized product owners supply source, rights and requirements; they do not own the manufacturing runtime. Portal-OS1 is optional. BEEMAX and ICVs require their own authorized identities; no operational worker was started. Engineering roles below assign responsibility within this implementation, not organizational approval.

### Dependencies and integration checkpoints

1. WS01 [intake](../src/factory/runtime/product_intake.py) → [discovery](../src/factory/runtime/execution_plan.py) → immutable snapshot and plan. WS02 capabilities, WS04 policies, WS06 destination metadata and WS08 checks consume the same scope. [Contract tests](../tests/test_programme_contracts.py) preceded implementation.
2. WS07 coordinates WS03 via the [existing run and branch seam](../tools/consolidated_export.py). Four concurrent lanes: unsigned Apple preparation, AAB preparation, APK preparation and Web → PWA. Copy the input map per lane over immutable bytes. Independent workspace, provider, acceptance and U06 evidence per job. PWA consumes only rechecked Web output; Chromium is exclusive. Local thread isolation is not OS sandboxing.
3. WS08 [pre-action and commit](../tools/destination_boundary.py) gates every result. WS04 rechecks per-branch proof. WS01 consolidates independently pinned evidence. WS05 and WS06 [review](../tools/programme.py) consume that index without changing it. WS02 discovery never dispatches. Gate B-SIM requires its own trusted outcome. Gate B-EXT is blocked.

| Stream / engineering owner | Status | Integrated result and acceptance test | Open dependency |
|---|---|---|---|
| WS01 Factory core | PASS | one local intake, five scoped identities; test_job_bindings and test_no_selection_drift | wider product corpus beyond this slice |
| WS02 native interfaces | PARTIAL | [discovery](../src/factory/runtime/native_capability.py) tests descriptor pin, duplicates and operation compatibility in test_native_descriptor_not_execution | owner implementations and attested compatibility |
| WS03 destination runners | PARTIAL | [U07 tests](../tests/test_consolidated_export.py) verify five isolated outcomes, replay, corruption and cancellation | native recipes and hosts |
| WS04 quality engineering | PARTIAL | [U06 tests](../tests/test_universal_qualification.py) exercise locks, gates, privacy and independent evidence | premium game, device and compliance proof |
| WS05 runtime QA | PARTIAL | [Chromium](../tools/web_browser.py) → [stage review](../src/factory/quality/programme.py); test_parallel_graph_runtime_and_custody | install, device, audio and human sessions |
| WS06 destination liaison | PARTIAL | package-bound DistributionScope; test_worker_exception_isolated_and_no_handoff and damaged ZIP test | approved bridge, independent receipts |
| WS07 coordination | PARTIAL | four-party barrier and ordered browser handoff; interrupted index test fails closed | MII worker and durable coordination |
| WS08 authorization and custody | PARTIAL | test_revocation_before_acceptance, test_unauthorized_branch and pinned restart; local transactional acceptance PASS | distributed freshness PARTIAL |

### External interface inventory

- Native first: MAX RENDER, MAX PHYSICS ENGINE, MVE, MGR, MAX-ANIMATION, MAX-MOTION, MAX PLAY: no verified Factory manufacturing or runtime binding. MAX-CORE: shared contracts and host adapter examples. MAX-SIM: [GateBSimVerifier.evaluate](../src/factory/runtime/sim_distribution.py) and prior synthetic simulation evidence, not executable game support. No commercial runtime required; Unity, Unreal and Godot remain optional.
- Factory-side native-capability/v1 requires name, semantic version, destinations and capabilities. Supply reviewed descriptor/pin pairs to review; exact SHA-256, unique name/version and matching operation (manufacture, runtime or export) required. Empty lists indicate no registration. PLANNED is the ceiling. Bind an actual implementation only after source, version, expected inputs/outputs, isolation, resource and owner tests; no dynamic imports.
- Inspected max-portal 7205d487557dbe105c9640faceef37fdbd2e88aa: max-core/adapters/registry.ts AdapterManifest and hosts.ts HostCapabilities provide identity and host storage/telemetry, not package publication. Android, iOS and Web host proxies do not prove a MAX-BRIDGE upload path. [DistributionScope and evaluate_distribution](../src/factory/runtime/distribution.py) evaluate precise local candidates against no live source. Version is the product version; profile version is the local adapter version, not an approved remote policy. Recheck on retry, never transfer from a cached verdict. No submission IDs, receipt, external binding or platform credentials.
- [MII findings](u03-mii-factory-contract.md): Portal max-core/runtime/index.ts Scheduler.schedule/advance and simulation/engine.ts SimulationModel are not a verified MII integration. Scheduler jobs are outside RuntimeSlice snapshot recovery. Existing pool seam now needs up to four outer workers and independent nested pools of two. MII instantiation, worker leases, durable cancellation and restart contracts remain unverified. No alternate scheduler.

### Demonstration and evidence index

Synthetic Studio Tally 1.0.0 (fixture/studio-tally), static micro-app, project programme. All five required. Intake 06d52cb84e6762cac2ff6748d07b4cc1ae49683fee13fc0c6cecaeeba24dbe01; source SHA-256 de2e52247748732107323a6380e6dbb8e9656f121221ef0f181a051f915bdb3e; production plan afa2326692cf6c27431615fc0ecca0ff743118ce4e649363ab4f31149a565398; execution 060125f37e6735122e8956ab35cd798d1fbc777b7046f86e3a1add59d821ee28. In programme-evidence.tar.gz use jobs/index.json (SHA-256 9dc3e3879e0996e95bf38b994bda78e4f7f67633c39f7288f75cb21dcaa69d35), jobs/job.json and review.json (review body SHA-256 1bf0d43b6f34d97ff39207dedb7430b696cf91ede610b9df3aaa0333225f8d22). Within jobs/<branch>/ read qualification.json, and only on accepted branches manifest.json, acceptance.json and site.zip. No native packages, manifests or signing.

| Destination | Job | Local outcome / destination | Qualification SHA-256 |
|---|---|---|---|
| android-direct | synthetic-a3df23abf27666f0364aa574dd60ddc2 | BLOCKED | 5f044547e59d56b83f67d56d8a4f37623241a64711c1c1700d5ac1a2558fbcd5 |
| google-play | synthetic-59d8f218ceae9bfeb8c8481f05df6c0c | BLOCKED | c8c1de1ad10dd8ad371e8271135e1e5f5cf8aa16280261520647a419e9d5e509 |
| ios-app-store | synthetic-772791a78f063cc5000c8f42ad0d14d2 | BLOCKED | 5e669adb3093369477d2f3c7185add8f8bad5e9fd4f0af54a24023d4dcd334be |
| web | synthetic-dae6f4dfcb4898f98630aa8a1dafa13f | PASS / PARTIAL | 8100c4c3d8c7411c64ff3da98954d31ee4175134bdc94a654d130af969b914d3 |
| web+pwa | synthetic-4f32e0108603c50ede1afbb0c2ea9fc5 | PASS / PARTIAL | 65f275d2730fc42ed8496c5b37c7d6f10f3f4ec55f66f74da8479b64fc853885 |

| Package | site.zip SHA-256 | manifest.json SHA-256 |
|---|---|---|
| web | 53464bd24630b767baa15c03808276f70234d22b191828d3625c13208b480c77 | d279ba5b2dc8ea8d68769b5d0c78e5e543e3ee6429f8d7004c5982e577460a46 |
| web+pwa | 7f406799107ad2ef2aa9a0ecc49d243134c65a6a56d15cfc600e7f47e65e84d0 | a5ca31643e86b6d81ffd9951e13ffdea1df5fa487202b0e0a395876a6bff0be2 |

jobs/coordination.json (branch-times/v1) records job digest and per-job monotonic start/end nanoseconds plus optional exception class. About 9.9 ms of four-way overlap; PWA started after Web ended. Telemetry is diagnostic only; a null worker exception does not imply a build. Before launch keep exclusive access to the shared Preview. Use [U07 commands](MAX-APP-GAMES-CONSOLIDATED-EXPORT-001.md) with a fresh fixture store for manufacturing, or the intact archive and independently retained original pin for read-only verification. Then:

```sh
PYTHONPATH=src python3 -m tools.programme "$ROOT/records" "$ROOT/input" "$ROOT/jobs" "$INDEX_SHA256" --startup-ms 5000
```

Exit zero for review means assessment completed, not delivery. The synthetic 5000 ms budget checks maximum observed navigation load time, not production policy. At 375 and 1280 px both branches initialized, displayed visible main content, responded to a click, incremented state and reported no JS errors. Worst observed times Web 34.2 ms and PWA 25.8 ms. PWA independently exercised install offer, offline launch, interrupted update, recovery and cache integrity. No installed-app proof, physical device, simulator, audio, desktop, MAX PLAY or MGR run. Human assessment is inapplicable to this micro-app and remains required for games. Missing view fields in earlier evidence stay NOT_VERIFIED.

### Universal reconciliation

[Detailed P01–P07 requirements, Apple and sibling implementations, tests and dependencies](u06-coverage.md) remain authoritative. The following are deltas and limits, not universal certification.

| Requirement → capability | Local proof | NOT VERIFIED |
|---|---|---|
| P01 reproducible Apple environment → UQ-01 | U06 repeat Web/PWA package comparison | Xcode and native repeat builds |
| P02 advanced gates → UQ-02 | separate runtime, update and integrity tests | complete destination policy suites |
| P03 supply chain → UQ-03 | inventory hashes, lock mutation rejection | transitive licenses and ownership |
| P04 premium game manufacturing → UQ-04 | Factory-wide budget evaluation, UI observations | frame pacing, GPU, memory, battery, stability and human playability |
| P05 Apple privacy and compliance → UQ-05 | separate entitlement and permission fixtures | required reasons, SDK declarations, owner and legal review |
| P06 deterministic recovery → UQ-06 | restart, fault isolation, changed branch quarantine | distributed checkpoints and cancellation |
| P07 premium evidence → UQ-07 | five proof hashes, two transactions, repeatable review | native runtime and independent operational custody |

### Environment, controls and history

Ubuntu 26.04.1 x86_64, writable local checkout, about 59 GiB free, Python 3.14.4 stdlib, GCC/G++ (GCC 15.2), Node 24.21, npm 11.19 and shared Chromium via coderabbit-agent-browser. Swift, Xcode, iPhoneOS SDK, codesign, Java/JDK, keytool, Android SDK, bundletool, aapt2, D8, zipalign, apksigner, emulators and KVM unavailable. No physical device verified. No usable Flutter, Unity, Unreal or Godot toolchain identified. Static HTML is not a compatible native template. Web local smoke does not remove the missing qualified adapter blocker.

AUTH-0 readiness is not permission. Synthetic AUTH-1 manufacturing and scoped AUTH-2 autonomy do not confer AUTH-3 external resources or AUTH-4 distribution. [LocalFence](../src/factory/runtime/acceptance.py) cannot prevent a remote revocation between refresh and durable commit. Require an authoritative Governor/custody conditional commit or acceptance receipt. Keep the six owner approvals separate. Profile disabled, nonproduction, zero spend, no external distribution. No credentials, private bindings, live execution, installation, deployment, submission or publication.

[History](MAX-APP-GAMES-ARCHITECTURE-TRACEABILITY-001.md) and [repository inventory](MAX-APP-GAMES-REPOSITORY-CAPABILITY-INVENTORY-001.md): the original project name is Founder-provided. Original submission, initial infrastructure qualification and MAX-AF-001 through MAX-AF-010 individually NOT RECOVERED in available Factory/Portal history. The Games Lane proposal did not transfer ownership. Local foundation 472df2e → reconciliation 3317a96 → atomic acceptance d12bbd6 → blueprint 7694e02 → intake 06371f6 → planning 2a6b81d → Web 9d79423 → Android ebf50a3 → Apple 6fe0425 → U06 → U07. Serial U07 dispatch is superseded; U01–U06 records retained. No evidence to declare original requirements abandoned.

### Validation and next work

39 fresh passes, no failures or skips: [contracts](../tests/test_programme_contracts.py) 2, [programme](../tests/test_programme.py) 3, consolidated 10, [Web](../tests/test_web_production.py) 12, universal 12. Run each via FACTORY_U03_PREVIEW=1 PYTHONPATH=src python3 -m unittest discover -s tests -p test_programme.py -v substituting its filename; serialize browser suites. Separate demonstration reproduced the pinned index after restart and two byte-identical review outputs. Reused unchanged standalone U01 19, U02 18, Android 13 and Apple 18 passes; two native SDK tests remain skipped. No full unrelated repository rerun.

1. Qualify one shared source with explicit reviewed native transformations, without running arbitrary imports. Provision separately approved offline workers: pinned macOS/Xcode, deployment SDK, asset compiler and unsigned archive validator; JDK, pinned Android platform/build tools and bundletool with separate APK and AAB validation. Run clean repeats and negative controls before requesting signing or devices.
2. In parallel obtain MAX-native runtime descriptors and owner test fixtures, MII lease/checkpoint evidence and device/human qualification budgets. Extend beyond static apps only on measured results.
3. Resolve Governor freshness, owner evidence custody and MAX-BRIDGE destination contracts before a separately authorized handoff. Keep credentials, retries with side effects and release out of this programme.

<!-- /coderabbit-ai-generated:v1 -->