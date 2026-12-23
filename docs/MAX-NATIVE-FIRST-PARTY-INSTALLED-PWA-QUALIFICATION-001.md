<!-- coderabbit-ai-generated:v1 -->

# MAX-NATIVE-FIRST-PARTY-INSTALLED-PWA-QUALIFICATION-001

**Installed gate: BLOCKED · Investigation: PARTIAL.** Proof World 1.0.0, 2026-12-23. Baseline 0ae6899c23809c362d420610896ec568b750bbd8, local branch task/max-native-first-party-installed-pwa-qualification-001. No changes to product, recipes, worker, acceptance, or [earlier qualification](MAX-NATIVE-FIRST-PARTY-PWA-MANUFACTURING-001.md).

| WS | Scope | Verdict | Observation |
|---|---|---|---|
| 1 | Environment | PASS | Shared Chrome 158 on Linux; agent-browser 0.38.2. Apps launcher accessible, empty. No OS launcher control demonstrated. |
| 2 | Installed identity | BLOCKED | Manifest and service-worker scope matched. No Proof World name or path in InstalledWebApps. |
| 3 | Standalone launch | BLOCKED | Observed browser mode only. No independent launcher invocation. |
| 4 | Offline after install | BLOCKED | Prior tab offline run is not an installed launch. |
| 5 | Session recovery | BLOCKED | Prior tab reload and interrupted-save recovery do not prove app close/relaunch. |
| 6 | Installed updates | BLOCKED | Prior tab tests covered activation, failed update, cache change and restoration only. |
| 7 | MAX PLAY / human | PARTIAL | Repeatable protocol below; no human observations or verified MAX PLAY binding. |
| 8 | BRIDGE / SIM | PARTIAL | Current handoff returned destination_evidence_unavailable. Existing incompatible SIM rejection preserved. |
| 9 | MII | PARTIAL | Graph and checkpoint source inspected. No durable Factory execution demonstrated. |
| 10 | Governor and custody | PARTIAL | Original local transactions reconciled. No installed acceptance or authoritative remote receipt. |

## What was observed

The unchanged ZIP was served at http://127.0.0.1:8744/proof-world/index.html in shared Chromium. All 15 served hashes matched. Both manifest and service-worker scope resolved to /proof-world/ on that origin. The manifest requests standalone display and has no explicit id. Retain the exact origin, port, directory, manifest URL and start URL for later comparisons; do not assume an installation at another URL is this instance.

The secure page had an active controller, 49 map cells and an install offer. Its only matching display mode was browser. Chromium's chrome://apps/ showed APP-HOME-EMPTY-PAGE. Target-only checks of chrome://web-app-internals/ found /proof-world/ in CommandManager, **not** InstalledWebApps. A command log is not registration of an installed app. The page exposes a related-apps API but declares no related applications; no negative inference was drawn from that API. These observations concern this Preview profile only. No install, launch flag, simulated display mode or second browser was used. The temporary worker was unregistered, scoped caches removed and server stopped.

## Acceptance protocol for the environment owner

1. Provide a preinstalled, dedicated persistent Chromium profile and access to its real launcher under approved local test conditions. Use the same verified ZIP, initially online. Record profile alias, OS and browser versions, origin, package and resource hashes, measured scope, manifest URL, actual installed app ID, registered launch URL and launcher entry. Record an independent launch trace and window evidence; an offer, a worker, a screenshot or display mode alone is insufficient.
2. Close all product windows and tabs. Launch from the registered entry, with no manual navigation. Verify app ID, new window, actual standalone display mode, in-scope URL and controller. Capture the initial world and save version. Record each trial ID, time, connectivity, evidence hash and observed failure. If installed identity cannot be established, stop all installed verdicts.
3. Verify complete precache. Close the app, disable networking before launcher invocation and verify a cold start with no server fallback. Check a known uncached request fails, required shell reads match the inventory, and the map, input and saved state remain available. Repeat online and offline from the launcher, not via reload.
4. On a dedicated new save, follow the human trial below. Close and launch twice, compare location, reputation, hour, events and save version, then reload and compare again. In an isolated automated trial interrupt a save as in the [existing probe](../tools/proof_world_browser.py), verify the old save remains valid after relaunch, then check a new save succeeds. Do not modify the accepted ZIP or an existing player profile.
5. Reconnect. On an isolated copy test a missing-resource candidate, a separately hashed version change, then restoration as in the [worker tests](../tools/web_browser.py). Check active worker and all cached resource hashes after each launcher restart. Reject mixed versions, stale assets, lost saves or more than one active scope cache. Preserve failed candidates as test-only evidence. Verify offline relaunch again.
6. Bind observations and reviewer decision to the exact app ID, artifact, session IDs, worker and authorization. Missing observations block the affected dimension. A witnessed mismatch fails it. Only independently reviewed evidence may support a new local qualification decision.

## Human trial (not performed)

Use a consenting evaluator with a pseudonymous trial ID. Record input method, viewport, accessibility needs if voluntarily provided, and assistance given. First ask the player to find the guide, describe the map and clock and try moving without hints. Record confusion, feedback, accidental moves and problems reading or reaching controls. Then use a separate fresh test save for the repeatable sequence:

- Greet twice, press Right, then use South, East, South. Confirm visible movement and that the obstacle at (3,3) blocks the last move at (3,2).
- Help the guide, read the reply and check reputation 4. Advance one hour to 9; check save v8 and relaunch as above. This tests explicit advance, not elapsed-time catch-up.
- Repeat with supported pointer and keyboard controls. Record missed or repeated input, perceived delay, legibility, clarity of collision and save feedback, and whether the player could recover unaided. Capture observed timings separately from subjective ratings. Record per task completed unaided / assisted / unable, comments, defects, evidence references and evaluator decision. No invented satisfaction score or automatic human pass.

MAX-CORE supplies grid transitions and time; Proof World's world.js and main.js handle local state and UI. Those functions do not provide an installed launcher or a MAX PLAY integration.

## Custody and independent boundaries

Original PWA ZIP d91f4c4333c5f8e5b729656101e707dc2c8cfec33c70c5f3087969f2d3a16385; Web ZIP a0202f1b8eeb194b7a2b92c7f8f66af44f7bbcd0a4c1c5259f2fb3f953cc2100. Original archive 7743c0e3e11d1b9b299cfd787c672ab9ff5b885545d0ff2e7ae95229c1b08129: 103 checksums verified, both run trees matched, both indexes rebuilt via tools/proof_world_pwa.py. Earlier 67 affected tests and 11-test rerun retained, not rerun for this evidence-only change.

- MAX-BRIDGE must bind a destination receipt, branch, artifact, installed identity and authorization. tools/programme.py only produced a candidate. Portal 7205d487557dbe105c9640faceef37fdbd2e88aa apps/worker/src/max-sim-distribution.ts still expects simulation scope, exact manifest and simulation inputs. Prior rejection retained; no external dispatch.
- Portal fbfe459d5741ca6438daa72f6dbee79652bea38f icvs/mii-execution.ts schedules up to four, stops scheduling on failure and drains active work. apps/worker/src/mii-lifecycle.ts:191 reads actor/run checkpoints, prefers terminal success and guards inserts with liveWriter. This is source evidence only. Factory destination_boundary.py records local task checkpoints. MII owners must demonstrate authenticated worker leases, durable evidence binding, cancellation, interrupted restart and authorized recovery against the same Factory job. Prior graph callbacks were synthetic.
- [Atomic acceptance](atomic-authorization-acceptance-001.md) orders local synthetic changes only. Governor and custody owners must condition acceptance on current decision, assignment, revocation generation and result digest in one authoritative operation, or issue an equivalent verifiable receipt with durable replay protection. Earlier local Gate A applies only to manufacturing. No authorization to install or distribute follows.

Profile: enabled=false, environment=nonproduction, max_spend_usd=0, external_distribution=false. No activation, provisioning, publication, push or merge.
