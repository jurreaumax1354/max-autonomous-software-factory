<!-- coderabbit-ai-generated:v1 -->

# MAX-NATIVE-FIRST-PARTY-WEB-MANUFACTURING-001

**PASS for local Proof World Web manufacturing, 23 December 2026.** Two isolated builds of authentic Proof World 1.0.0 produced the same 27,259-byte deployment ZIP and passed local Gate A. Local synthetic authority only. No consolidated acceptance, external readiness, PWA, installation or native-device claim.

Factory branch coderabbit/create-private-factory-repository/406cf6be started clean at bb18d1e20dedaf694dbd9fd07ab0f9395cc91eaa. Resulting commit: resolve with `git log -1 --diff-filter=A --format=%H -- src/factory/runtime/first_party_web.py`; the external proof-world-web-manufacturing.json records its exact SHA after commit. Portal local/beemax-factory-interoperability-001 remains at 7205d487557dbe105c9640faceef37fdbd2e88aa. No previous reference source or test evidence edited.

| Track | Verdict | Boundary |
| --- | --- | --- |
| WS01 | PASS | Reviewed reference inventory, pinned model sources, host and closure verified. |
| WS02 | PASS | Versioned recipe linked five ES modules and CSS; generated entry integrity and package manifest. |
| WS03 | PASS | Only reviewed bytes admitted. No product script executed during intake or linking. |
| WS04 | PASS | Source, recipe, branch, output, browser and transaction digests correlated. |
| WS05 | PASS | Linked U01 Web revision, explicit U02 selection and U03 branch. |
| WS06 | BLOCKED | U07 requires fixture-only rights. Its consolidated contract cannot accept this real product. |
| WS07 | PASS | Two Chromium viewports, interaction, interrupted save and reload verified. No human playability verdict. |
| WS08 | PASS | Byte-identical independent builds. Cancellation, replay and quarantine tested. |
| WS09 | PARTIAL | Real MII graph exercised locally. No durable Factory worker binding. |
| WS10 | PASS | Local synthetic provider and atomic acceptance only. Distributed freshness PARTIAL. |
| WS11 | BLOCKED | Neither native worker is available; no native execution attempted. |
| WS12 | PASS | 108 checks passed, two unrelated installed-toolchain checks skipped. |

## Reproduce locally

To run the finished package alone, unzip proof-world-web.zip into an empty directory. From there run `python3 -m http.server 8173 --bind 127.0.0.1` on a free loopback port and open the loopback URL in Chromium. Use a dedicated origin to avoid unrelated saved worlds. The server must serve JS and CSS with correct MIME types. No Portal, Node, build tools or network service needed at runtime. Stop with Ctrl+C.

To rebuild from the trusted checkout, use Node 24.21.0, Python 3.14.4, the pinned Portal Git objects and a private empty work area. The [original extraction](../products/proof-world/build.mjs) is trusted host code, never a script selected from an intake. It reads pinned Git blobs and transforms TypeScript; the production recipe consumes its ES-module source tree, not a prequalified ZIP.

```sh
node products/proof-world/build.mjs ../max-portal /tmp/pw-source
PYTHONPATH=src python3 -m tools.proof_world_web /tmp/pw-source /tmp/pw-store --previous "$WORKSPACE_ROOT/output/proof-world-reference-product.json" > /tmp/pw-plan.json
```

Inspect the request, recipe, tool status and digest in that plan. Supply the **reviewed** top-level sha256 as REVIEWED_PLAN below, never an imported configuration value. With the [exclusive shared Chromium preview](u03-web-operator.md) running on 127.0.0.1:8743, registered and open at its benign landing page, run:

```sh
PYTHONPATH=src python3 -m tools.proof_world_web /tmp/pw-source /tmp/pw-store --previous "$WORKSPACE_ROOT/output/proof-world-reference-product.json" --local-test-plan "$REVIEWED_PLAN" --jobs /tmp/pw-jobs
FACTORY_U03_PREVIEW=1 PROOF_WORLD_SOURCE=/tmp/pw-source PYTHONPATH=src:tests python3 -m unittest -v test_first_party_web
```

Use new directories for each independent reproduction. The previous evidence argument links the original U01 history. If omitted, a fresh independent record starts with the same reviewed product, without claiming historical continuity. Reconcile before retry: retain failed attempts, never overwrite an existing job or infer acceptance from site.zip. No automatic resume or real grants.

## Trusted input and transformation

- WS01: [reference extraction](MAX-NATIVE-REFERENCE-PRODUCT-EXTRACTION-001.md) ZIP SHA-256 2de2f65cb92725eb16c6aa65bb31acd84d024297b433719eafb464f48a53b288. Its eight files matched a fresh source export. Product manifest SHA-256 015498d84a6ab4caf25aaf7fe9ff32147c0fa18141fd6bf6dea75bfc3219f76d is pinned independently in [the recipe](../src/factory/runtime/first_party_web.py). Check that pin before trusting inventory. Require exact source bytes and no extras. HTML → map.css + main.js → world.js → max-core/world/proof.js → max-core/simulation/engine.js → max-core/state/value.js. The Guide re-export uses the same proof module. No other assets, dynamic imports, backend or external runtime imports.
- WS02–03: max-native-esmodule-web/v1 resolves this reviewed static grammar only. The release digest allowlist, not the import pattern, enforces the security boundary. Unreviewed changes (including embedded script logic or CSS references) require a new review and pins. U01 enforces size, count, path, ZIP and link controls without extraction. No downloaded dependencies or imported code execution in discovery or linking. The linker processes dependency leaves first, rewrites relative imports and entry URLs to SHA-256 filenames, adds subresource integrity for styles and module entry, generates product.json, launch.txt and manufacturing.json. No silent dependency substitutions. The internal manifest covers every other member; the outer manifest covers all ten, including that manifest. ZIP writing uses the existing isolated Python child with empty environment and resource limits.
- WS04–06: [planning](../src/factory/runtime/execution_plan.py) accepts first_party=True separately from existing profiles, using only a matching Web request and compatible U03 host. The original U01 rights reference was inspection-only. [Local tooling](../tools/proof_world_web.py) reconciles the independently pinned original record and appends a Web-only revision under this directive. Rights metadata is not a grant. [U03](../tools/web_production.py) re-discovers, checks the plan, permits individual tasks, links and hashes in parallel, reopens the ZIP and rechecks inputs at acceptance. The existing static HTML subset is unchanged. [U07](../tools/consolidated_export.py) requires fixture-only scope in _combined and has its own branch dispatch, expected profiles, U06 replay and destination requirements. A profile-specific extension needs approved non-fixture eligibility, equivalent revalidation and delivery policy. No fixture alias or bypass.
- WS07: [browser verifier](../tools/proof_world_browser.py) stages the reopened bytes in a temporary preview directory, checks all ten HTTP digests/MIME types from the neutral page (application CSP denies fetch), then executes only the manufactured entry and module graph. Browser-native Web Locks, crypto, localStorage and DOM; no external calls. Two viewport widths (375/1280), all 49 cells, character and obstacle geometry, interaction, arrow input, obstacle (3,3), final position (3,2), reputation 4, hour 9 and version 8 checked. A test-only Storage write interruption leaves the prior primary intact. Reload retained the last committed state. No page or console errors detected. Dedicated temporary save keys cleaned; document unload stops execution. Only the 2D view, no Three.js, MGR, MAX PLAY or human gameplay assessment.
- WS08–10: SyntheticProvider validates the exact job derived from the execution digest, project, workspace, principal and action. The plan includes the source, product, task graph, recipe implementation hash, adapter and checkpoint. The selected scope and output bind through [the local boundary](../tools/destination_boundary.py) and [atomic acceptance](../src/factory/runtime/acceptance.py). Synthetic flags describe local execution and authority, not the origin of Proof World. Audit binds the browser record and ZIP to the fresh package decision. Distributed revocation freshness remains PARTIAL pending Governor and evidence-custody conditional commit or authoritative receipt. Local Gate A is not authorization for Gate B, resources or distribution.
- Portal MII branch coderabbit/marketplace-commerce-instantiation/cf4d5e60 at fbfe459d5741ca6438daa72f6dbee79652bea38f: icvs/mii-execution.ts executeMiiGraph ran dependency, fan-in, four-callback concurrency, full/partial reuse, interruption, cycle and synthetic Web-stage ordering cases. MiiLifecycle checkpoints are Portal journal code, not an approved Factory lease or cancellation service. Keep the existing Factory coordinator until MII owners verify assignment, custody and teardown.
- WS11: Linux x86_64. Android environment owner: no JDK 17, SDK 35, AAPT2, D8, Gradle, zipalign, bundletool, adb or emulator. Apple environment owner: no macOS, stable Xcode, Swift, Apple Clang, iPhoneOS SDK, actool or simulator. Devices not verified. No provisioning or installation.

## Evidence and verification

First final run SHA-256 values (second run has distinct job, checkpoint, transaction, timing and acceptance records):

| Object | Digest |
|---|---|
| Source tree | 612eb8627ff6f778a10777f40ca35dccf279c8a0a263fe0bc2fd97f45bfb4ad7 |
| Intake | 6f9d3c7fef1fe28f9555e11158f536eb8ae4e27599e908ff8820b70574b545a7 |
| Production plan | 9e8f517ed896d488092b351d1fa7af4d52b7851463fcc8426a5021349ce69c3b |
| Execution | ab52f6adb399721e2be295ec463b599bb1e7a67b80fdbed8ba47f11e2720e355 |
| Recipe | ffc75c3ccd2cdaae650be6df41aa8816124845a691f15779a6667057cd7dbe93 |
| ZIP | a0202f1b8eeb194b7a2b92c7f8f66af44f7bbcd0a4c1c5259f2fb3f953cc2100 |
| Internal manufacturing manifest | f14377c10a138b685fa97a69c844c8bcc85694b1ada266ac715c50bd9b02cf33 |
| Acceptance | 4585232883d37ec548377499f4e0159f1fa42660a0f2404cfd07579de62e0dae |
| Outer delivery manifest | 3b839a05842d396269e64b3e536a96197d277d494c425906569d2f7ca67f354a |
| U06 qualification | 1a2d8c6c2d6af32d1892c2926989a09cde0ec6ba498b3d37c1d81b497678d0ae |

Both jobs reproduced identical ZIP bytes and internal manifests. Independently recomputed U06 assess, compared every entry digest, reconciled both jobs as COMPLETE locally with LOCAL_ONLY disposition. External delivery, destination qualification, update/recovery certification and human playability remain false. No PWA inference.

[Ten new tests](../tests/test_first_party_web.py) passed, including untrusted changes, stale authorization, interruption, denial, revocation after browser verification, duplicate acceptance, restart and corruption quarantine. All nine affected existing suites ran: engine discovery, Web production, Android production, iOS production, universal qualification, consolidated export, programme, programme contracts and common source. 98 passed; only installed Android and Xcode build cases skipped. Separate unchanged U01 (19), worker (5) and standalone (7) passes carried forward, excluded from new counts. Full Portal suites not run; Vitest/D1/Playwright dependencies unavailable.

Outputs: proof-world-web-{manufacturing,source-inventory,artifact-manifest,qualification,reproducibility}.json, native-workers-web-manufacturing.json, mii-web-manufacturing-integration.json, proof-world-web.zip, proof-world-web-evidence.zip (two raw job trees and plans), proof-world-web.png, proof-world-web-{tests,regression}.txt. Preserve the acceptance and qualification digests outside the job directory.

[Operational profile](../config/nonproduction-readiness.json) unchanged: enabled=false, environment=nonproduction, max_spend_usd=0, external_distribution=false. No deployment, live grant, external transfer, signing, spending, protected change, push or merge.
