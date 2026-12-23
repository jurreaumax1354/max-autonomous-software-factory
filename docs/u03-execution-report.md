<!-- coderabbit-ai-generated:v1 -->

# MAX-APP-GAMES-WEB-PWA-PRODUCTION-001

**PASS for bounded synthetic static Web and independent PWA production** on Linux, Python 3.14.4, shared Chromium 158. Factory parents 06371f65 and 2a6b81d3. The [Web guide](u03-web-operator.md), [PWA guide](u03-pwa-qualification.md) and [MII integration contract](u03-mii-factory-contract.md) define the limits.

## Final Studio tally evidence

| Branch and job | site.zip SHA-256 | manifest.json SHA-256 |
|---|---|---|
| web · synthetic-2f9a991c08c98461139f5834d6af6e99 | 475ef0f31b8a89d429ac5ab0052fe7c70cdfb2c931adaa851c17ea0fff97ffc0 | 482656e3405b878ebc963ca613126c85aac8b12fdf26ef22f4f78387dc9688a9 |
| web+pwa · synthetic-3dcddb62473aff75fb74a6885e749b32 | 795470dcd8d486ce1c02efd585023160feb666fa5ece6869199ddbdbc13384ef | c7d5102e89d08889465a6dd44cc67487e2a9de655d4c987b0ddbda89b7bf8ec8 |

The output evidence archive contains source, intake record, execution.json, results.json and jobs/{job}/. Both reconciled COMPLETE. Manifests bind a specific intake checkpoint and execution plan. Re-registering identical input can change the checkpoint and therefore the job and manifest, without changing the ZIP.

[Tests](../tests/test_web_production.py): run `FACTORY_U03_PREVIEW=1 PYTHONPATH=src python3 -m unittest discover -s tests -p test_web_production.py -v` with the documented preview. Twelve passed including repeat builds, parallel barrier, duplicate rejection, broken resources, rejected scripts, browser outage, revocation, offline failure, interrupted commit and corruption. Without the preview flag four browser tests are explicitly skipped. U02 regression: `PYTHONPATH=src python3 -m unittest discover -s tests -p test_engine_discovery.py -v` (18 passed). Existing React/Vite and Flutter source fixtures exercise discovery, not builds.

## Remaining dependencies

| Owner | Evidence still needed |
|---|---|
| MII / environment | Approved worker interface, persistent leases, recovery, cancellation and independent custody. No MII runtime verified. |
| MAX-BRIDGE / product | Real engine dependencies, reviewed product-specific recipes, independent runtime validators. Flutter and Vite unavailable; no arbitrary script fallback. |
| QA | Device installation and standalone launch, cross-browser and human accessibility testing, full security and performance budgets. Chromium offered installation; no actual OS installation. |
| Governor / Factory custody | Remote conditional commit or authoritative receipt. Distributed freshness PARTIAL; only local synthetic acceptance qualified. |
| Destination owner | Separate outcome evidence and applicable authorization. Gate B-SIM not evaluated; Gate B-EXT blocked. |

No deployment, operational grants, binding, production signing or activation. Existing zero-spend nonproduction profile preserved.