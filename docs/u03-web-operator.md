<!-- coderabbit-ai-generated:v1 -->

# U03 · local Web production operator guide

Use the trusted checkout and Python 3.11+ on the local POSIX host. Only synthetic nonproduction work is supported. The input is a U01 static export using rights_reference fixture-only. A fixture label is not a grant. Use the [intake procedure](MAX-APP-GAMES-INTAKE-PLAN-001.md) with product ID sample-game, engine static HTML, targets web and optionally web+pwa. Keep the source immutable and the trusted store, execution file and empty output directory separate. Example index.html:

```html
<main><h1>Studio tally</h1><p>Tap to count.</p><button type="button" data-count="0">Count</button></main>
```

The [adapter](../src/factory/runtime/web_package.py) rebuilds a deliberately small static subset using escaped text, allowlisted tags and attributes, local PNG images with alt, a trusted counter runtime and CSS. Use a fragment without inline handlers, dynamic imports, externally hosted resources or product scripts. It rejects unreviewed extra assets. Treat this as a synthetic micro-app profile, not a general game renderer.

## Prepare and run

Use a private empty /tmp/u03-preview (mode 0700), place a benign index.html there and run `python3 -m http.server 8743 --bind 127.0.0.1 --directory /tmp/u03-preview`. Register its loopback URL with cloud Preview. Confirm the shared Chromium session with `coderabbit-agent-browser open http://127.0.0.1:8743/`. Reserve that session for one run: viewport and offline state are changed. Never serve the intake store or arbitrary source. Stop the local service after qualification.

From the Factory checkout, supply the independently retained checkpoint in HEAD_DIGEST and select the explicit Chromium planner profile. Example trusted paths below:

```sh
PYTHONPATH=src python3 -m factory.runtime.execution_plan /trusted/plans sample-game "$HEAD_DIGEST" /approved/export --chromium > /trusted/u03.json
PYTHONPATH=src python3 -m tools.web_production /trusted/plans sample-game "$HEAD_DIGEST" /approved/export /trusted/u03.json /trusted/jobs --synthetic
PYTHONPATH=src python3 -m factory.runtime.acceptance "/trusted/jobs/$JOB_ID"
```

[Production](../tools/web_production.py) reproduces the full plan, checks the registry pin and snapshot, then uses existing job-scoped synthetic decisions. U02 planning alone stays non-dispatchable. The local adapter profile v1.1.0 requires shared Chromium instead of claiming the default Lighthouse check passed. No credentials, grants or network deployments. The only build command is isolated Python -I -B -S with a fixed packer, empty environment, ten-second timeout, five CPU seconds, 256 MiB address space and 24 MiB output ceiling. No untrusted script runs. These limits apply to the packer, not the browser or entire host.

## Evidence and restart

Per job preserve site.zip, manifest.json, audit.jsonl, acceptance.json and report.json. Verify the original manifest, file map, transaction, authorization evidence and audit against independently held checkpoints. Require COMPLETE; do not release an orphan ZIP. Failed or partial jobs require quarantine and [read-only reconciliation](atomic-authorization-acceptance-001.md). Never overwrite a duplicate job. Use a new authorized attempt root for recovery. Report Gate A only for the local synthetic scope. See [PWA](u03-pwa-qualification.md) and [coordination](u03-mii-factory-contract.md).