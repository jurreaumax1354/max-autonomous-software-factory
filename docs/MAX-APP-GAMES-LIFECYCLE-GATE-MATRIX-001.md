<!-- coderabbit-ai-generated:v1 -->

# MAX-APP-GAMES-LIFECYCLE-GATE-MATRIX-001

MAX-APP-GAMES-UNIFIED-PIPELINE-001 · [Inventory](MAX-APP-GAMES-REPOSITORY-CAPABILITY-INVENTORY-001.md) · [Architecture](MAX-APP-GAMES-ARCHITECTURE-TRACEABILITY-001.md) · [23 stages](MAX-APP-GAMES-PRODUCTION-CAPABILITY-MATRIX-001.md) · [Tiers](MAX-APP-GAMES-FIVE-TIER-MATRIX-001.md) · [Adapters](MAX-APP-GAMES-PLATFORM-ADAPTER-MATRIX-001.md) · **6/8** · [Acceptance test](MAX-APP-GAMES-ONE-INPUT-MULTI-OUTPUT-QUALIFICATION-001.md) · [Roadmap](MAX-APP-GAMES-IMPLEMENTATION-ROADMAP-001.md)

## Control points for MAX AUTONOMOUS APP & GAMES FACTORY

Use the [authorization policy](governance/manufacturing-authorization-policy.md) and [completion requirements](standards/gate-qualification-requirements.md). Numbers below index the production matrix. Gates apply to every selected destination. This is the required extension, not evidence of a live adapter.

| Stage | Decision and authority | Evidence required to advance | Stop / recovery |
|---|---|---|---|
| 01–05 intake and planning | AUTH-0 demonstrated readiness and AUTH-1 approved objective before protected work | Product, project, repo, job, owner, source digest, tier, budget, targets, acceptance plan, authenticated principal and decision | Unknown rights or toolchain: report unsupported; no silent target drop |
| 06–10 orchestration | AUTH-2 scoped autonomous work; separately AUTH-3 for protected external integrations, signing resources, credentials or spend | Verify assignment, executor, capability, environment, audience, action, limits, expiry and revocation before action and during work | Isolate blocked dependencies; continue independent authorized work. No inherited authority from BEEMAX |
| 11–20 candidate checks | Independent QA and target validation | Candidate bytes, listing, signer identity where required, reproducibility comparison, current profile and evidence for all applicable checks, human evaluation where needed | Quarantine failures, bounded repair within scope; changes invalidate dependent results |
| 21–22 commit and delivery | Fresh exact acceptance before delivery manifest; finalize Gate A before operator delivery | Transaction, decision, assignment, audit head, content hashes, manifest digest and final report per target. Aggregate references each selected result including PWA when requested | No aggregate completion if any selected check missing, stale, failed or blocked. Preserve partial diagnostics separately |
| 23 simulation | Separate scoped simulation permission and Gate B-SIM | MAX-SIM simulated event chain, signed attributable receipt, exact package and release; independent freshness, trust and replay checks | Rejection, rollback or unverifiable receipt cannot count as publication |
| 23 external | AUTH-4 for exact destination, account, target, version and action; Gate B-EXT evaluates outcome | Eligibility, declarations, validated payload, authorized submission, attributable response and designated completion evidence | Distinguish packaged, validated, submitted, processing, accepted, rejected and published. No inferred release, no automatic retry of uncertain submission |

## Durable acceptance and evidence custody

[Local acceptance](atomic-authorization-acceptance-001.md) is qualified for synthetic jobs only. F:src/factory/runtime/acceptance.py serializes participating local changes, checks freshness and commits before manifest creation. Require reconcile state COMPLETE; freeze unconfirmed transactions, quarantine inconsistencies and retain incomplete work outside delivery. Never recover authorization from files. New target types require reviewed compatibility with this invariant before enabling export. Link the parent index to immutable target manifests; never edit an accepted manifest to add a platform.

Distributed freshness **PARTIAL**: Governor may revoke after the last response but before persistence. Require a Governor and Factory custody conditional commit or authoritative acceptance receipt bound to exact decision, withdrawal state and result, durable replay protection and independent checkpoints. Reauthorize reads. New source, policy, signing identity, asset, dependency or tool versions require impact review and fresh affected acceptance.

F:src/factory/runtime/distribution.py and F:src/factory/runtime/sim_distribution.py evaluate separate outcomes. MAX-SIM is the approved simulation destination; its local test key and Python package profile confer no operational trust. Neither success confers authority.

[Six owner records](operational-connection-readiness-001.md): BEEMAX transport, ICVS identity, execution environment, Governor provider, SIM trust and Factory custody remain prerequisites for their respective integrations. Program approval, independently verified owner decisions and job authorization are distinct. No dispatch implied; 0/6 verified here. Preserve [disabled profile](../config/nonproduction-readiness.json): enabled=false, environment=nonproduction, max_spend_usd=0, external_distribution=false.
