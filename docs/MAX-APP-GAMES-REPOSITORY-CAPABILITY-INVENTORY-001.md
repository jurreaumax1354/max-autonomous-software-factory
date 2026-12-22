<!-- coderabbit-ai-generated:v1 -->

# MAX-APP-GAMES-REPOSITORY-CAPABILITY-INVENTORY-001

MAX-APP-GAMES-UNIFIED-PIPELINE-001 · **1/8** · [Architecture](MAX-APP-GAMES-ARCHITECTURE-TRACEABILITY-001.md) · [23 stages](MAX-APP-GAMES-PRODUCTION-CAPABILITY-MATRIX-001.md) · [Tiers](MAX-APP-GAMES-FIVE-TIER-MATRIX-001.md) · [Adapters](MAX-APP-GAMES-PLATFORM-ADAPTER-MATRIX-001.md) · [Gates](MAX-APP-GAMES-LIFECYCLE-GATE-MATRIX-001.md) · [Acceptance test](MAX-APP-GAMES-ONE-INPUT-MULTI-OUTPUT-QUALIFICATION-001.md) · [Roadmap](MAX-APP-GAMES-IMPLEMENTATION-ROADMAP-001.md)

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:1974092473f3e85309008f35871e41c6d77763838cf9fef8a30b67b0a7a8d595 -->

## Recovery ledger · 2026-12-22

**Project of record: MAX AUTONOMOUS APP & GAMES FACTORY.** The Founder amendment establishes the identity, independent submission at the start of MAX-GAMES development and intended continuity. The exact original submission, timestamp, initial infrastructure assessment, original repository before the visible history, and contemporaneous use of that name are **NOT RECOVERED**. Do not date the project from this Git root or infer a rename event. The current repository uses “MAX Autonomous Software Factory”; “MAX APP/GAMES deployment pipeline” describes this project's product. No repository change is implied.

### Provenance and recovery limits

- [Factory task](/code/tasks/406cf6be-6523-4ebd-a893-b020d5a56ca8) begins with MAX-FACTORY-GITHUB-001 (authority reference MAX-AUTO-FACTORY-EXEC-INT-001): independent private repository, main, README, ignores, governance and security checks. The GITHUB-005/006 records distinguish the initially public empty personal repository from the later Founder-selected private repository ID 1507433858. Private access, main and protections are historical reports, not fresh remote verification. INIT-001 established README, .gitignore, config, docs, src and tests in the local root. No evidence equates INIT with AF-001.
- Searched available project files, both reachable Git histories and visible task titles for MAX-AF numbering, app/games factory and deployment names. [Games task](/code/tasks/c330c1b7-f171-4ea8-97bd-bdb0fc317314) starts at WP-MGO-011 in available history: Selene narrative pilot, MAX-CHESS second class. Later MGO and MGEOS work covers ICV, custody, concurrency and recovery. [Games enterprise task](/code/tasks/7e6ca3ca-0cb6-4758-ba47-12f1904af578) requests independent creative production and governed collaboration. [Independent checkpoint](/code/tasks/4d98d6d7-48b8-4679-9b71-dbe9f92bad00) concerns Chess; [infrastructure task](/code/tasks/26d5eb04-f5a0-4fbe-9c25-8647761e523b) concerns the Institute. None proves AF qualification. Searches cover accessible records and excerpts only; no claim about inaccessible transcripts, earlier shallow history or detached archives.
- The [governing source audit](governance/governing-source-register.md) is a different reconciliation. Its five architectural references do not supply ten AF briefs. See Architecture for the individual ledger. Neither absence nor renumbering proves cancellation, duplication, abandonment or supersession.

<!-- /coderabbit-ai-generated:v1 -->

**Finding:** reuse the independent Python Factory, import an existing product snapshot and add destination tooling. The accessible implementations do not form a multi-output deployment system today.

Paths prefixed F: and P: are relative to these inspected Git roots. Use `git show <revision>:<path>` in the corresponding local checkout. These are local snapshots, not publication claims.

| Key | Repository · branch · revision | Scope |
|---|---|---|
| F | jurreaumax1354/max-autonomous-software-factory · coderabbit/create-private-factory-repository/406cf6be · `d12bbd69113eaa34ae5cde5e0eeb870e79a3a89f` | 27 reachable commits from HEAD. Production control plane, not an individual product. |
| P | jurreaumax1354/max-portal · local/beemax-factory-interoperability-001 · `7205d487557dbe105c9640faceef37fdbd2e88aa` | Four visible commits, shallow root `ce6db3fe13bb40dea03a7717b33733520214f553`. Earlier work only where recoverable from tracked records. |

Searched workspace checkout map, both Git trees and visible history, dependency files, CI, setup and platform scripts, names, registries, product docs, test and output records. Only F and P were available. P:docs/architecture/MAX-REPOSITORY-OWNERSHIP-ADR.md is proposed; it identifies Planetary as independent, not a demonstrated build provider. No separate MAX-GAMES, MAX-APPS or MAX-BRIDGE checkout identified. This cannot rule out private implementations elsewhere. Ownership here means system responsibility, not a named appointee.

## Existing code and recovery decisions

| Evidence | Audit result and use |
|---|---|
| F:src/factory/runtime/local.py LocalFactory.run; F:src/factory/runtime/readiness.py select_scaffold; F:src/factory/runtime/scaffolds.py PROGRAMS | **PASS** bounded local production only. Ten fixed local-python entries; retain plan, task isolation, repair and checksums. No general importer. F:config/factory.json defaults repairs to zero; no tracked Factory CI workflow found. |
| P:docs/architecture/max-games-production-pipeline.md and P:docs/architecture/max-game-orchestrator-v2.md | **PARTIAL** design. P:icvs/games-project-plan.ts gamesProjectPlan drafts eight steps through review; a build plan is not a build. P:docs/architecture/first-production-release.md includes sports/storefront goals outside this product. |
| P:docs/products/selene-wanderer-brief.md and P:apps/selene_wanderer/README.md | **PARTIAL** first proof selected in brief. Flutter draft, volatile story choices, no approved canon or release. Git subtree `a601cd698b55181032fecaec7e272d73857e5aa0`. Preserve as import fixture after permission; require a completed candidate for acceptance. |
| P:apps/selene_wanderer/lib/main.dart SeleneApp, P:apps/selene_wanderer/lib/story/story.dart, P:apps/selene_wanderer/pubspec.yaml and P:apps/selene_wanderer/pubspec.lock | **PARTIAL** runnable design and tests. Version 0.1.0+1, Flutter and material_ui; no declared Flame or Firebase dependency. P:scripts/validate-selene.sh pins Flutter 3.50.2, enforces lock, analyzes, tests and builds Web. Its single JS checksum omits the rest of the delivery. No build executed here. |
| P:apps/marketplace/src/main.tsx → P:apps/marketplace/src/chess/MaxChess.tsx | **PARTIAL** real Web game, subtree `a54a734c650dbe4d6d73f22539f2cc71dc72836c`. React, Vite, chess.js and Three; depends on router and shared Pages hook. PGN export is user content, not application packaging. Import the dependency closure, not just the chess directory. |
| P:package.json, P:package-lock.json, P:apps/marketplace/package.json, P:.github/workflows/ci-marketplace.yml, P:.github/workflows/max-core.yml | **PASS** source wiring: npm workspaces, Marketplace typecheck/Vite build, Vitest, Worker and core checks. Separate remote migration/deploy jobs must stay excluded. P:apps/marketplace/src/chess/__tests__/chessRules.test.ts and P:apps/worker/test/chess-reviews.test.ts are reusable tests, not fresh CI evidence. |
| P:apps/worker/d1/migrations/0007_universe.sql; P:icvs/releases.ts productTypes | **NOT VERIFIED** MAX-APPS generator. Division and app package category exist. F:src/factory/runtime/tier_micro.py provides local utility generation only. Request authoritative app source, lock and owner mapping. |
| P:max-core/adapters/hosts.ts, P:max-core/adapters/registry.ts, P:adapters/registry.ts, P:portal_bridge.dart | **NOT IMPLEMENTED** destination build family in these surfaces. Host storage/telemetry/purchases, registry state and Portal IPC respectively. Root registry re-exports core. **NOT VERIFIED** separate MAX-BRIDGE service and owner. |
| P:docs/UMBRELLA_OVERVIEW.md | **NOT VERIFIED** active IP/catalog binding. Use the mandated identity role; require independent title, rights and asset evidence. |

## History that changes the plan

- F `472df2eaa3c0f049c9d386d4e0ade44c4abe73b8` contracts → `1d17624f6c785b729923c402c02224fced9acdfc` five CLI examples → `e3018aa45ec74c634335abc30dd74029f8d9a750` fixture chain → `b8543b32e1bd23b0001df5514e1e6dc14ff8339c` offline authorization bridge → current acceptance. Keep the latest commit requirement; earlier manifests alone no longer suffice.
- P `fb7f92d2424a78ff6258f68df0db9397b02c41a5` simulator and `c92bd4e33bb9bdc0423660a2ed5c3e90d6ee3624` BEEMAX tool precede the current five-job runner. Neither implements store delivery.
- P:MAX-CHESS-REMEDIATION-002/TEST-RESULTS.md reports 70 historical unit passes and browser reruns. P:MAX-CHESS-PUBLISH-REBASE-005/RECONCILIATION.md describes another base. Bundle head `3ecc6a03f8fb166fea9abc02f545a37386ef64db` is an archived ref, not asserted ancestry. Verified P:MAX-CHESS-PUBLISH-REBASE-005/MAX-CHESS-REBASE-005.patch against its SHA256SUMS. Only MainLayout among five modified source/test paths matches the patch postimage prefix; current exportGame is PGN-only versus the historical FEN option. Recover regression intent, never apply the patch wholesale or transfer its pass count.

## Evidence convention

PASS = verified within stated scope; PARTIAL = material limits; FAIL = observed failed criterion; NOT IMPLEMENTED = absent in searched code; NOT VERIFIED = insufficient evidence. Maturity is separate: designed (decision), documented (specification), scaffolded (skeleton), implemented (code), locally tested (observed check), cross-process tested (correlated run), platform qualified (target evidence accepted), operational (authorized service proof), externally published (destination proof). No automatic promotion. The 174-test Factory log and five local cross-process traces are prior evidence at F; current checks re-read artifacts without manufacturing. No mobile, PWA, external publication or current Portal CI pass inferred.
