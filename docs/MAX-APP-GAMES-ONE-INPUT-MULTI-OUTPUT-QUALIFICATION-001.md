<!-- coderabbit-ai-generated:v1 -->

# MAX-APP-GAMES-ONE-INPUT-MULTI-OUTPUT-QUALIFICATION-001

MAX-APP-GAMES-UNIFIED-PIPELINE-001 · [Inventory](MAX-APP-GAMES-REPOSITORY-CAPABILITY-INVENTORY-001.md) · [Architecture](MAX-APP-GAMES-ARCHITECTURE-TRACEABILITY-001.md) · [23 stages](MAX-APP-GAMES-PRODUCTION-CAPABILITY-MATRIX-001.md) · [Tiers](MAX-APP-GAMES-FIVE-TIER-MATRIX-001.md) · [Adapters](MAX-APP-GAMES-PLATFORM-ADAPTER-MATRIX-001.md) · [Gates](MAX-APP-GAMES-LIFECYCLE-GATE-MATRIX-001.md) · **7/8** · [Roadmap](MAX-APP-GAMES-IMPLEMENTATION-ROADMAP-001.md)

## U07 acceptance specification · NOT IMPLEMENTED

Prove one source → four independently usable exports. Do not use the five Python jobs as substitutes. Proposed first input: the completed, rights-cleared revision of Selene & The Wanderer, subject to product-owner approval. P:docs/products/selene-wanderer-brief.md and P:apps/selene_wanderer are a draft starting point only. Resolve its actual pinned SDK, lockfile, assets, production identifiers, signing authorities, privacy declarations, tests, device/browser matrix and numeric performance budgets. Missing prerequisite → BLOCKED, no fabricated fixture success. A later independent app intake must exercise the same interfaces.

## Reproducible procedure for the future operator

1. Freeze the approved source tree read-only. Record one product ID, version, revision, SHA-256 tree digest, dependency closure, project, repository, tier, authorization references, profile versions, rights and listing texts. Check clean inputs and required execution resources. Predeclare exact launch time, frame time, memory and Web transfer ceilings per reference device, measurement units and approved exceptions.
2. Proposed CLI (not installed): `factory plan --input product.json --targets ios-app-store,google-play,android-direct,web --profile web+pwa --out plan.json`. Repeat planning in a new root; canonical plan digests excluding invocation metadata must match. Also exercise a Web-only plan without the optional profile.
3. `factory build --plan plan.json --out run` dispatches authorized isolated recipes with no manual source edits or target switching. Run independent `factory verify --plan plan.json --run run` against reopened packages and independently stored execution evidence. Test both story endings and restart, including Listen to the quiet → Continue together → Start again where applicable. Preserve illegal-transition tests from P:apps/selene_wanderer/test/story_test.dart and UI tests from P:apps/selene_wanderer/test/app_test.dart. Capture screenshots of actual approved builds.
4. Require the adapter matrix for every selected target. Test iOS with approved archive validation and a corresponding test-device build; verify Play bundle contents and generated test splits; install and update the actual Direct APK; launch Web at root and intended base path with touch and keyboard. On each required browser/device run three cold starts and a complete path, retaining raw samples; all checks and declared budgets must pass. Independently install, disconnect, reopen, upgrade and remove PWA. Record accessible interactions and human experience findings. No store upload.
5. `factory export --run run --out delivery` after reconciliation. Rebuild cleanly, compare deterministic content and document only preapproved nondeterminism (e.g. signing timestamps); verify each final signature independently. Record zero source mutations, zero unexpected files and zero unexplained differences.

## Output and test oracle

- delivery/ios-app-store/: validated archive, signed App Store export, identity, privacy and listing pack.
- delivery/google-play/: signed AAB, split tests, listing and declarations.
- delivery/android-direct/: signed installable APK, install, checksum and upgrade instructions.
- delivery/web/: deployable tree, routing and header configuration and operating guide. Optional web+pwa evidence references its exact Web base and any changed bytes.
- Each export has its own manifest, validation report, SHA-256 inventory, build and tool provenance, source and dependency references, QA, rights, acceptance transaction and evidence references. delivery/report.json and a human-readable summary list every requested target, including blocked ones. Preserve each reason, owner and retry condition. Never export failed candidates as delivery.

Independent verifier algorithm (proposed): require exactly one row per requested target/profile and no extras. For each row match plan digest, product, version, execution scope and target. Recompute every file and manifest digest, verify accepted audit linkage and require every applicable blocking requirement to have current accepted evidence. Require no failed mandatory checks and a reconciled Gate A record for each output. Aggregate PASS only for four of four plus every selected profile. Exit 0 for PASS, 1 for failed assertions, 2 for unmet prerequisites; report both if mixed, failure takes precedence. Gate B-EXT stays blocked without separate authority.

## Negative controls

Swap APK for AAB, alter one byte, change application ID, remove screenshots, duplicate a row and substitute another attempt's receipt: each must fail locally and bar aggregate PASS. Remove Mac capacity: iOS blocks while authorized siblings continue. Omit worker update proof: Web may pass, selected PWA cannot. Revoke before acceptance: no accepted result or delivery manifest. Interrupt after commit: follow reconciliation, no inferred delivery. Repeat same request: no second acceptance; changed plan under same key must conflict. No test here constitutes a live release.
