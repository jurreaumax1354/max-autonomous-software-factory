<!-- coderabbit-ai-generated:v1 -->

# U06 · Universal manufacturing qualification standard

Scope: local synthetic U01–U05 attempts only. [Coverage](u06-coverage.md) · [Run evidence](MAX-APP-GAMES-UNIVERSAL-QUALIFICATION-001.md)

## Evidence contract: manufacturing-evidence/v1

Use the existing [Web](u03-web-operator.md), [Android](u04-android-operator.md) and [Apple](u05-ios-operator.md) runners. Their public run and CLI arguments are unchanged. Each opened run branch writes one qualification.json in its exclusive job directory, after success or handled failure. Requests rejected before opening a workspace, duplicate dispatch and branches never scheduled due to unmet dependencies are not new attempts. Abrupt host loss may leave no record. Quarantine that case. A record is never a manufacturing grant.

[Assessment](../src/factory/runtime/qualification.py) verifies the U02 body and U01 file inventory, binds job, plan and target to the audit, calls [reconcile](../src/factory/runtime/acceptance.py), checks result scope, signing policy and hashes, and reopens Web ZIPs. Xcode and Android structure and signing observations rely on their respective adapter validations, not independent device runs. The immutable sidecar is outside the original acceptance transaction. It cannot repair or change that transaction.

| Fields | Interpretation |
|---|---|
| schema, synthetic, job, target, product, source_sha256, intake_checkpoint, production_plan_sha256, plan_sha256 | Bind the exact revision and synthetic destination attempt. A null repository revision leaves the content digest as snapshot identity. |
| environment, sbom, compliance | [Provenance](../src/factory/quality/provenance.py) records host and U02 observed tool versions, configured-variable booleans only, browser agents, SDK constraints, recipe and configuration digests, file and asset hashes, declarations and dependency gaps. Tool paths and requirements are not observed compiler versions. |
| tasks, checkpoints, build_events, authorization, failures, cancelled | U02 dependency graph and observed task, execution, failure and provider references. PWA depends on the Web package checkpoint in the sibling audit. No event is invented for a missing measurement. |
| evidence_sha256, signing, artifact_sha256, manifest_sha256, transaction, accepted_at | Hashes of present audit, transaction, report, manifest and candidate. Candidate bytes alone establish neither validation nor acceptance. |
| browser, quality_gates, performance, stages, acceptance_state, disposition | Separate observations, tests, local acceptance and recovery. Null, NOT_VERIFIED or false means no affirmative proof. LOCAL_ONLY is not platform, distribution or legal clearance. |

Operators retain the SHA-256 of each qualification.json in independent custody at creation. On restart, before use:

```bash
PYTHONPATH=src python3 -m factory.runtime.qualification "$JOB_DIRECTORY" "$SOURCE" "$RETAINED_SHA256"
```

Use trusted private directories. Never generate the expected pin from suspect data. Nonzero status or QUARANTINE excludes the candidate from downstream selection; isolation is logical, not a file move. Retain all evidence, investigate changed source and audit hashes, and reauthorize a separate attempt. No implicit resume. Missing proof, changed bytes, interruption, cancellation and unconfirmed acceptance cannot become LOCAL_ONLY by retrying a report. A later check is mandatory: a historical record alone does not attest current storage integrity.

## Gate and performance policy

[Gate registry](../src/factory/quality/universal.py) selects minimum checks by product, engine, target and workload. Additional gates are additive. Profiles: 2d, 3d, multiplayer, simulation and immersive. Select explicitly for mixed workloads. Native device checks are absent on Web. Desktop is planning only.

Call review(record, budgets=..., reports=..., profiles=..., additional=...) only after reconciliation. For each local test, provide raw JSON bytes and a separate trusted test-runner SHA-256 pin. JSON requires scope (job, target, transaction, plan_sha256, artifact_sha256), gate, procedure and boolean passed. A digest binds bytes, not author identity. Retain the derived review alongside its input pins separately. Review rejects duplicates, wrong scope and protected decisions; it cannot change lifecycle, authorization or legal status. A missing collector leaves a gate unverified.

Use performance(budgets, measurements) for independently obtained observations in the units of METRICS. FPS and stable_session_rate are minima; other limits are maxima. Rates use 0–1. No default thresholds. Browser startup_ms is worst observed viewport load time, storage_bytes is package size and asset_bytes counts classified source assets. These do not measure installed size, device startup or game frame time. No approved budget implies no performance verdict.

## Runtime and playability

1. Package checkpoint plus bytes shows generation. Integrity requires a reconciled, scoped result. Destination policy qualification and authorized delivery are separate and remain false in this profile.
2. Local browser launch and two viewport smoke checks bind to the same job, browser evidence digest and artifact. Only an observed counter change proves the fixture interaction. An installation offer does not prove an installed PWA. Offline, interrupted update, replacement, restoration and corrupt-cache checks apply to PWA alone.
3. APK installation, split installation, iOS simulator and device behavior need independent lab evidence. An archive, signature or local Gate A cannot substitute. Runtime smoke is not full compatibility.
4. A game additionally requires [independent human review](standards/human-gameplay-qualification.md). No automated gate grants human playability. Product owner review remains necessary for experience applicability and licensing.
5. Signed acceptance, external distribution and SIM receipts remain distinct from these observations. No automatic next-stage authorization.

The local SBOM is not a complete dependency audit. Exact npm lock conflicts, missing licenses and absent integrity fields are findings. Actual package bytes and transitive licensing require separate verification. U01 does not ingest arbitrary Apple privacy manifests. Android permission names and iOS entitlements have different collectors; no policy or owner approval is inferred.
