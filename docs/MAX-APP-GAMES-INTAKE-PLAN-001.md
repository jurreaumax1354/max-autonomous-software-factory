<!-- coderabbit-ai-generated:v1 -->

# MAX AUTONOMOUS APP & GAMES FACTORY · U01

## Operator procedure

Use Python 3.11+ on a local POSIX filesystem with hard links and directory fsync. Supply an approved, quiescent, read-only source export, a separate operator request and a private trusted record directory outside it. Never run from an imported working directory. Do not put credentials, signing secrets or customer data in any input. From the Factory repository root:

```sh
PYTHONPATH=src python3 -m factory.runtime.product_intake /trusted/plans \
  --source /approved/export --request /approved/request.json
PYTHONPATH=src python3 -m factory.runtime.product_intake /trusted/plans \
  --verify sample-game "$RETAINED_AUDIT_SHA256" --source /approved/export
```

Use the printed audit_sha256 as the independently retained checkpoint, never a value fetched from suspect storage. Verification without --source checks only the record history. A nonzero exit requires investigation; preserve the original records and compare independent checkpoints. After interruption, ignore .pending-* files. If no checkpoint was captured, independently review the source and complete chain before trusting a recovered head. Never edit, truncate or reconstruct the history by hand.

### product-intake/v1 example (synthetic)

```json
{
  "contract": "product-intake/v1",
  "product_id": "sample-game",
  "product_name": "Sample game",
  "product_version": "1.0.0",
  "product_type": "game",
  "owner": "synthetic-studio",
  "project_id": "synthetic-games",
  "repository": "fixture/source",
  "rights_reference": "fixture-only",
  "tier": "micro",
  "targets": ["ios-app-store", "google-play", "android-direct", "web", "web+pwa"],
  "platforms": ["web"],
  "runtime": ["browser"],
  "engine": ["static HTML"],
  "scope": ["plan only"]
}
```

All fields through rights_reference plus targets are required. Use game or micro-app. Use stable staff-side product and project IDs and a source reference, never a Marketplace entitlement. The owner, project, repository and product type cannot change under an existing ID. Product ID, project ID, version and optional source_revision are ASCII tokens of up to 96 characters starting alphanumeric, with dot, dash and underscore also allowed. Without a revision the tree hash is the snapshot identity; never reuse a pinned revision for changed bytes. The original repository remains authoritative. No product store, clone or duplicate project is created.

Tier is optional and operator-declared: micro, standard, advanced, connected, enterprise_immersive. No automatic assignment. Optional arrays of nonblank strings: platforms, runtime, permissions, capabilities, network, backend, authentication, storage, licenses, third_party, privacy, compliance, build_requirements, engine, resources (estimates with units), scope. Omission records uncertainty; [] is an explicit empty declaration. These are assertions, not proof. Request JSON is limited to 64 KiB; duplicate keys and unknown fields fail. Missing identity or rights reference rejects intake. Rights authenticity, budgets, third-party closure and platform support remain review obligations.

### Source profile and limits

[Inspector](../src/factory/runtime/source_snapshot.py): local directory or single-root ZIP with files directly at the product root. Export clean source without .git, installed modules, nested dependency roots, binaries or generated releases. No remote fetch, extraction, package installation or imported code execution. ZIP supports stored and deflated data, no archive comment, encryption or split volumes. Limits: 8 MiB archive, 512 entries including directories, 2 MiB per file, 16 MiB combined, 16 path components and five seconds cooperative inspection deadline. Use local storage; deadlines cannot interrupt a stalled filesystem call.

Reject unsafe paths, links, special files, executable modes, unexpected binary headers, unsupported extensions and ambiguous names. Only the inspector's enumerated UTF-8 source/config formats and recognized media headers are supported. Header checks are not malware clearance. Use one recognized entry (index.html, index.js, main.py, __main__.py, lib/main.dart or supported src/main.*). Direct static HTML references are checked; dynamic loading, transitive imports and runtime compatibility remain unverified. Root npm direct declarations must agree with packages-based locks; missing required resolutions reject. Other detected manifests are inventoried for review. A missing supported build recipe, missing npm build script or unknown framework is a blocker in a planning record, never a runnable fallback.

### production-plan/v1 and custody

[Planner](../src/factory/runtime/product_intake.py) binds the sorted inventory (relative path, byte count and SHA-256), request, source and configuration digests, findings, job, stages, target prerequisites and output checks. Canonical bytes use the existing acceptance encoder: UTF-8 Python json.dumps with sort_keys=True, allow_nan=False, default ASCII escaping and spacing. Plan hash excludes audit time and sequence. Targets are sorted and unique. PWA requires Web; each profile has its own evidence. Declared support never sets technical support, buildability, qualification, export or authorization. Desktop is reserved.

A planning job uses the intake digest, not an execution grant. Each product has sequential JSON records with previous audit hash, timestamp, plan hash and ExecutionRecord evidence; audit_sha256 covers all fields except itself. Exclusive publication prevents overwrites. Concurrent losers must reconcile before retry. Identical current input is idempotent. Source, configuration, target or scope changes append a revision requiring fresh review. Retain the exact source externally; no source payloads are stored. Recheck the independent head before each new intake and before handoff. Local hashes alone cannot prove authorship or detect full history replacement without a trusted checkpoint.

Only planning is available. Never execute a plan or pass it directly to the BEEMAX inbox. U02 must independently match exact source, scope and reviewed recipe; protected actions require the existing [provider](../src/factory/runtime/authorization.py), current assignment and [durable acceptance](atomic-authorization-acceptance-001.md). Distributed Governor freshness is PARTIAL pending an authoritative receipt or conditional commit. No Gate A, delivery manifest, Gate B-SIM, AUTH-3 or AUTH-4 follows from intake.

Run `PYTHONPATH=src python3 -m unittest discover -s tests -p test_product_intake.py -v` for the [offline examples and failure tests](../tests/test_product_intake.py).
