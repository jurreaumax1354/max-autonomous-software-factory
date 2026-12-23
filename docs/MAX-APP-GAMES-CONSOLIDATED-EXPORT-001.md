<!-- coderabbit-ai-generated:v1 -->

# U07 · MAX-APP-GAMES-CONSOLIDATED-EXPORT-001

**PARTIAL.** Base Factory 21d5fffc56f884dd74a5a50d0bdfdf06c4fcfab8. One Studio Tally 1.0.0 synthetic static micro-app (fixture/studio-tally), all five targets required. Two independent local packages; no platform or delivery clearance.

## Contract and operation

[Consolidator](../tools/consolidated_export.py) · [planner](../src/factory/runtime/execution_plan.py) · [U06 evidence standard](u06-qualification-standard.md) · [P01–P07 reconciliation](u06-coverage.md)

Use a private trusted Linux test root and the [shared Chromium procedure](u03-web-operator.md). Use only input/ and request.json from the evidence archive in a fresh test root. The request must be product-intake/v1 with fixture-only rights, explicit targets, and Web selected for PWA. Do not serve the workspace. From the checkout:

```sh
PYTHONPATH=src python3 -m tools.consolidated_export "$ROOT/records" "$ROOT/input" "$ROOT/jobs" --synthetic-request "$ROOT/request.json"
PYTHONPATH=src python3 -m tools.consolidated_export "$ROOT/records" "$ROOT/input" "$ROOT/jobs" --verify "$INDEX_SHA256"
```

The first command calls [register](../src/factory/runtime/product_intake.py) once and resolves one combined execution-plan/v1. The operator retains the printed digest independently as INDEX_SHA256. Both commands exit 1 on PARTIAL; verify the JSON and digest, not just the exit code. Optional destinations must be explicitly named via repeated --optional during creation; at least one must remain required. The Factory derives synthetic providers only for selected fixture jobs. No delivery command exists.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f8c6f7018f434df4750e213d53c77302e35371445b7dc7870347f65f811fcc7d -->

- jobs/job.json (consolidated-export/v1) binds U01 intake, project, source inventory digest, plan, U02 execution digest, catalog pins, capabilities, required and optional sets, shared tasks, host, detected engine, per-target recipes and deterministic job IDs. Profile-specific request views narrow target selection only. No alternate source, wrapper or engine substitution. The operator must trust the checkout and retain original inputs.
- Shared input bytes are checked against the U01 record. [Web](../tools/web_production.py) precedes dependent PWA packaging. [Android](../tools/android_production.py) gets separate Play and Direct calls. U07 blocks disposable signing even if tools appear. [Apple](../tools/ios_production.py) retains unsigned-only handling. At U07 dispatch was serial; [parallel construction](MAX-AAAS-FACTORY-PARALLEL-CONSTRUCTION-001.md) now overlaps independent native and Web branches, retaining exclusive browser use. The [common boundary](../tools/destination_boundary.py) rechecks authorization and preserves atomic acceptance. No additional scheduler.
- jobs/index.json links individual workspaces, qualification digests, task outcomes, authorization references, acceptance transactions, runtime stages, package inventory and manifests. Only locally accepted and reconciled files are indexed as output. No file move or second copy is required. Blocked work records a failure, not a delivery manifest.
- An exclusive claim under the trusted intake store prevents reusing the same execution in a different output root. Never delete it to retry. Pins are local custody assumptions, not authenticated operational receipts. A crash before index publication requires isolation and operator investigation. No index means no consolidated acceptance. Preserve the original records and seek separate authorization for any new attempt.
- Verification is read-only. It checks the pinned index, job and claim, reconciles intake, recomputes each assessment against the current audit and artifacts and compares the U06 pins. Changed source or aggregate integrity fails the operation. A changed individual branch loses eligibility; preserve its evidence in quarantine. Do not treat a changed review digest as a replacement trusted pin.

<!-- /coderabbit-ai-generated:v1 -->

## Verdict

COMPLETE requires all required branches to be reconciled and destination-qualified with runtime and applicable playability proof. A raw local PASS is insufficient. U06 currently supplies no external platform clearance. Optional failures remain visible. Any accepted local progress short of completion gives PARTIAL. Without progress, precedence is REJECTED (including denied authority), QUARANTINED (missing/inconsistent evidence), FAILED (execution failure), BLOCKED (unmet prerequisites). Invalid scope and tampered consolidated inputs fail closed before a trustworthy verdict. Delivery is always false. No local qualification implies operational clearance.

## Demonstration and artifact index

- Intake: 3964c6986de1dba3761b4f16b2b318bae502e150aa103e631892a64f3649a99f
- Source: de2e52247748732107323a6380e6dbb8e9656f121221ef0f181a051f915bdb3e
- Production plan: 97b3f89177603a02f5657aa49845bf8f2faa229f1a999a185cfcddf38015a3c9
- Execution plan: 6b93253ecfcf816925c1a9cc59773f278fec6aadeb88aa98efe00ef82c36902a
- Index SHA-256: efed6074043db520f82c809810e47db5d128455b3fe08637cb12858798308e36

Task outputs: u07-index.json and u07-evidence.tar.gz. In jobs/&lt;job&gt;/ see qualification.json and audit.jsonl for each row. Web and PWA also contain site.zip, manifest.json, acceptance.json and report.json. The local adapter qualification gap from U02 remains visible even when the restricted U03 smoke passes.

| Destination | Job | Local result and artifact SHA-256 |
|---|---|---|
| Web | synthetic-e9fd4e63c55d1d9d795305ff39e38be1 | PASS 53464bd24630b767baa15c03808276f70234d22b191828d3625c13208b480c77 |
| PWA | synthetic-3f86841a5b66bec6544f4bad0d794e86 | PASS 7f406799107ad2ef2aa9a0ecc49d243134c65a6a56d15cfc600e7f47e65e84d0 |
| Google Play | synthetic-da015644ef7a716e1a8f174611232f5a | BLOCKED: no Java project, JDK, SDK or bundletool |
| Android Direct | synthetic-0b67c129763b7e9dffdbb73630c5b288 | BLOCKED: no Java project, JDK, SDK, apksigner or zipalign |
| Apple iOS | synthetic-aa4376b1a0329498e06f7c6953d4dea9 | BLOCKED: no native template, macOS, Xcode or SDK |

## Qualification and remaining work

A separate CLI process reproduced the original index. [Ten U07 tests](../tests/test_consolidated_export.py) passed including revocation, failed siblings, interrupted publication, replay, custody, unauthorized selection and forged completion. Regressions passed: U02 18, U03 12, U04 13, U05 18 and U06 12. Two installed-SDK builds skipped. U01 unchanged suite carried forward; real intake exercised here. Test with FACTORY_U03_PREVIEW=1 PYTHONPATH=src python3 -m unittest discover -s tests -p test_consolidated_export.py -v after preparing Preview.

Web and PWA both launched and responded in shared Chromium. Only PWA has offline/update evidence. No device installation or game playability claim. Next: qualify a common source profile with reviewed native recipes and prepared offline workers. Hardware, policy, legal review, signing custody and distribution authorization are separate. No live operations.

MAX-FACTORY-MAX-NATIVE-TECHNOLOGY-DOCTRINE-001: [U06 native targets](../src/factory/quality/universal.py) remain planning registrations. No required Unity, Unreal or Godot dependency. MAX PLAY and MGR execution are unverified. [MII](u03-mii-factory-contract.md) worker and durable checkpoint interfaces remain unverified; Portal MAX-CORE's in-memory scheduler is not a substitute. Factory owns acceptance, MAX-BRIDGE platform integration and Governor authority. [Distributed freshness](atomic-authorization-acceptance-001.md) remains partial pending authoritative conditional commit or receipt.
