<!-- coderabbit-ai-generated:v1 -->

# U03 · independent PWA profile

Follow [Web production](u03-web-operator.md), selecting both web and web+pwa. The PWA prepare node depends on the exact verified Web package. A Web rejection blocks its dependent profile. A PWA rejection preserves Web acceptance. A Web-only request never produces a PWA. Keep distinct workspace roots, authorization decisions, manifests and browser evidence.

The profile derives a scoped standalone manifest, local 192 and 512 pixel PNGs, registration code and a [service worker](../src/factory/runtime/web_worker.js). Existing manifest.webmanifest, icon192.png, icon512.png or sw.js files must match the generated profile bytes; arbitrary worker logic is not supported. Deployment would require a dedicated secure scope, correct MIME types and review of real product branding. Use only the controlled preview during qualification.

[Browser checks](../tools/web_browser.py) verify delivered hashes and MIME types, image dimensions, secure context, manifest fields, browser installation offer, active controller, offline shell fetch and reload, failure of an uncached offline request, and runtime behavior. Require an actual beforeinstallprompt event within the observation window. Browser heuristics may block this profile. No prompt is accepted and no device application is installed.

Each version binds the shell inventory and registration scope. An incomplete install deletes its candidate cache. A successful replacement removes older versions only for that scope. The test attempts a missing-resource update, verifies continued service from the old version, then activates a changed shell and restores the original. It corrupts one cached response and requires rejection before restoring it. Only test copies are modified. Offline state is reset in finally; after a hard interruption use `coderabbit-agent-browser set offline off`, check the test scope, remove only its temporary registration/cache and quarantine its job.

Browser smoke checks are not full accessibility, battery, performance, device installation or publication qualification. No external distribution capability follows from the local verdict.