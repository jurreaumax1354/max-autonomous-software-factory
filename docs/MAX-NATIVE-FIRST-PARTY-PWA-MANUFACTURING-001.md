<!-- coderabbit-ai-generated:v1 -->

# MAX-NATIVE-FIRST-PARTY-PWA-MANUFACTURING-001

**Local Gate A: PASS under synthetic authorization. Overall: PARTIAL.** Installed launch and operational handoff are blocked. Base 5cbc16494c36bb765698f7685fb6c9845bbd2ecf. The post-commit pwa-regression-evidence.json identifies this report's commit, tree, commands and evidence hashes.

| Workstream | Status | Result |
|---|---|---|
| WS01 | PASS | Separate local derivative and plan; Web-only U01 retained. |
| WS02 | PASS | Scoped standalone manifest, existing generic 192 and 512 PNGs and theme from map.css. |
| WS03 | PASS | Scoped registration, 14 precached files, interrupted candidate rejected, replacement, cleanup and rollback verified. |
| WS04 | PASS | Offline controlled reload, 375 and 1280 px interaction, collision, guide, manual clock, interrupted-write recovery. |
| WS05 | PARTIAL | Chromium install offer and controlled tab launch PASS. Installed standalone launch BLOCKED: no installed-app session in Preview. |
| WS06 | PASS | Two clean stores; byte-identical ZIP, inventory and manifest. Independent receipts. |
| WS07 | PASS | Separate derivative index with Web prerequisite and independent web+pwa acceptance; destination qualification remains false. |
| WS08 | PARTIAL | MAX-SIM rejection reproduced. MAX-BRIDGE transport and authenticated destination receipt unavailable. |
| WS09 | PARTIAL | Actual MII dependency graph verified with synthetic callbacks, not a durable worker binding. |
| WS10 | PARTIAL | Local synthetic Gate A PASS. Remote Governor freshness and custody unresolved. |
| WS11 | PASS | 67 affected tests incl. original Web, fixture, negative and local governance cases. |
| WS12 | PASS | Reconstructed custody, pinned hashes and local operator instructions. |

## Local contract

[Recipe](../src/factory/runtime/first_party_pwa.py) max-native-esmodule-pwa/v1 and [operator](../tools/proof_world_pwa.py) first-party-pwa-manufacturing/v1 accept exactly Proof World 1.0.0, source 612eb8627ff6f778a10777f40ca35dccf279c8a0a263fe0bc2fd97f45bfb4ad7. This is a derivative of a pinned [Web acceptance](MAX-NATIVE-FIRST-PARTY-CONSOLIDATED-EXPORT-001.md), not an expansion of its Web-only U01 request. Restore input/source (index.html, main.js, world.js, map.css, product.json and max-core/{simulation/engine,state/value,world/proof}.js), jobs and accepted-store from the verified Web custody archive. The original product, its rights, Web plan and U07 fixture contract stay intact.

Factory reconciles the parent via tools/consolidated_export.py, rechecks U02 discovery, and binds the separate local mandate, catalog, recipe, Web checkpoint and expected ZIP into a derivative plan. U03 [production](../tools/web_production.py) uses the existing destination boundary, synthetic action checks and atomic acceptance. Only a reconciled Web package checkpoint satisfies the extra dependency. The adapter consumes all six linked assets and product metadata from that ZIP; only the shell, launch guidance and manufacturing metadata change alongside new PWA resources. Approval is for this release and test scope only.

Use each branch's roots entry for relative manifest and evidence paths. The parent index is pinned at 9c9bd800fcca562a996c465cefa1cc651cdad14cbe768b9b7cb5aa95f4a805a4. Web ZIP a0202f1b8eeb194b7a2b92c7f8f66af44f7bbcd0a4c1c5259f2fb3f953cc2100 remains separate from web+pwa. Reconciliation recomputes U06 from the audit, immutable source, receipt and actual files, checks the execution claim and compares the rebuilt index with an independently held pin. Never retry an interrupted claim in its store or promote orphan files. A failed PWA leaves Web independently verifiable.

## Chromium and offline contract

Use a dedicated secure origin, correct JS/manifest MIME types and stable subdirectory. The PWA uses the existing origin-local save key; do not share an origin with other installations. Shell registration runtime.js requests ./ scope and bypasses the HTTP cache for worker updates. The derivative CSP permits same-origin requests and workers. No external dependencies. Product palette #102e2a; generic Factory icons are not approved brand artwork.

[Worker](../src/factory/runtime/web_worker.js) keys caches by scope and shell digest. On install, fetch without credentials or HTTP cache, check each digest, discard a failed candidate. Activate immediately, delete obsolete caches only in scope and claim clients. Only listed GETs are served with digest verification. Replace deployments coherently; reload after an update. No background sync or automatic recovery from storage eviction is claimed.

| Operation | Connectivity and evidence |
|---|---|
| First load and updates | Online required. Chrome 158 emitted beforeinstallprompt, decoded both icons, activated and controlled the tab. OS install and standalone launch require a supported installed session. |
| Offline reload | Network disabled, uncached request failed, all 14 shell responses hash-verified. Responsive map and interactions at 375 and 1280 CSS pixels. |
| Offline state | Two greetings, keyboard and tap movement, obstacle collision, guide help and manual hour advancement. Position (3,2), reputation 4, hour 9, save v8 survived an interrupted write and reload. Elapsed-time catch-up and human playability not assessed. |
| Reconnect | Synthetic missing resource rejected without losing the active cache. Changed runtime comment activated a new cache; restoration returned to the original digest. Exactly one cache per scope after each transition. Corrupt cached content refused. |

## Evidence and reproduction

Two fresh copies of the same custody tree, same deterministic branch key, different receipt transactions. Both produced 35,986 bytes, 15 files. The first comparison incorrectly required byte-identical external acceptance manifests. The only differing field is browser_sha256 (unique preview scopes and timings); both bind their own measurements. All ZIP bytes including the embedded manifests match.

| Evidence | SHA-256 |
|---|---|
| PWA site.zip | d91f4c4333c5f8e5b729656101e707dc2c8cfec33c70c5f3087969f2d3a16385 |
| manifest.webmanifest | 1e3828aacadef945522d024801875db3199344f7c04f8350d7dbd0165a47a72a |
| sw.js | e054accdce45f527d7b4949da31da699bed25a7e2cf48abf7fa7085a40d7b766 |
| Run A index | e103d6adca6e22737538c28697253c4525c429eb5fa024778744e14d5de20c16 |
| Run B index | a081282aeb4480e0df76a662a98d42c6b0928a72c3fdde34acfcdab8d819425b |

Follow the [U03 guide](u03-web-operator.md) on the reviewed host with shared Preview exclusively reserved. Verify first-party-custody.zip SHA-256 cbf36bc30bb1e184ecd36aab1646ac297b4ec00b31155b3c948b3a4f297bc916 before extracting to /tmp/base15. Use a fresh copy for each independent experiment, never to resume an uncertain job. Run serially:

```sh
cp -r /tmp/base15 /tmp/pwa15-3
PYTHONPATH=src python3 -m tools.proof_world_pwa /tmp/pwa15-3 --synthetic
PROOF_WORLD_CUSTODY=/tmp/base15 PROOF_WORLD_EVIDENCE=/tmp/base15/input FACTORY_U03_PREVIEW=1 PROOF_WORLD_SOURCE=/tmp/base15/input/source PYTHONPATH=src:tests python3 -m unittest -v test_first_party_pwa test_first_party_export test_consolidated_export test_first_party_web test_web_production test_atomic_acceptance test_governor_bridge >/tmp/pwa-regression.log 2>&1
```

Python 3.14.4 on Linux x86_64. No failures or skips. The [PWA suite](../tests/test_first_party_pwa.py) passed again (11 tests) after the final pre-index evidence check; counted once. Unaffected suites including native builds, general intake/discovery, common source, full Portal and device suites not rerun. See the evidence bundle for both local trees, probe scripts and logs.

## Outstanding authority and integration

- MAX-BRIDGE: tools/programme.py _handoff returned destination_evidence_unavailable. Carry branch, source, recipe, execution, ZIP, manifest and qualification digests through an approved transport; require separate destination qualification, AUTH-4 and verified receipt.
- MAX-SIM: Portal 7205d487557dbe105c9640faceef37fdbd2e88aa apps/worker/src/max-sim-distribution.ts rejects web+pwa scope and the richer deployment manifest. Even normalizing the target for a negative test leaves a shape mismatch and missing simulation files. No authorization callback occurred.
- MII: Portal fbfe459d5741ca6438daa72f6dbee79652bea38f icvs/mii-execution.ts executeMiiGraph ran the derivative tasks with a supplied Web checkpoint and synthetic callbacks. Four-wide scheduling, joins, existing-result reuse, interruption propagation and cycle rejection verified separately. MII owns leases, cancellation and durable checkpoint custody.
- Governor and evidence custody: [local fence](atomic-authorization-acceptance-001.md) orders synthetic changes only. Require an authoritative conditional commit or equivalent receipt to close the remote revocation race. No independent title evidence, deployment permission or Gate B.
- Worker owners: no approved JDK/Android SDK or macOS/Xcode workers. Native branches not instantiated. Preview cannot establish physical installation.

Profile preserved: enabled false, environment nonproduction, max_spend_usd 0, external_distribution false. No live grants, spending, installation, signing, external writes, push, merge or deployment.
