<!-- coderabbit-ai-generated:v1 -->

# Tier and platform qualification matrix

**Status: DOCUMENTED_ONLY.** These are design inputs and source observations
verified on 2026-12-22, not active profiles or evidence of compliance.
Create independent profile versions per destination and contextual variants for
device category, account and effective time. Resolve authoritative source
changes and applicability at each qualification and release decision.

## Factory tier additions

All tiers must satisfy common technical qualification, applicable gameplay
qualification and all applicable destination requirements. The following are
MAX requirements, not automatically external store mandates. Apply each item
when relevant to the product, with an evidence-backed non-applicability reason
otherwise; game-specific checks cannot be silently dropped for a game.

| Tier | Additional MAX qualification |
| --- | --- |
| 1 — Micro | Core gameplay correctness, input responsiveness, device compatibility, basic performance and stability, functional packaging. |
| 2 — Standard | Progression integrity, save/persistence behavior, economy integrity where applicable, extended regression, UI and accessibility. |
| 3 — Advanced | 3D rendering, physics consistency, animation integrity, GPU performance, memory management, asset and scene optimization. |
| 4 — Connected | Multiplayer synchronization, server authority, latency/load, abuse prevention, network security, failure recovery, persistent-state integrity. |
| 5 — Enterprise/Immersive | Simulation validity, VR/AR comfort where applicable, distributed reliability, advanced security, resilience/recovery, operational monitoring, scalability and system integrity. |

## Destination profile design

| Independently versioned profile | Applicable checks and evidence to resolve |
| --- | --- |
| Google Play / Android | Target API for submission and device category; supported devices; Data Safety including third-party SDK behavior; app content declarations; Play Console account eligibility/testing; package/signing validation and actual Play responses. |
| Apple App Store / iOS | Current App Review guidelines, app completeness and on-device performance; privacy manifests and privacy disclosures; listed third-party SDK requirements; signed package/build validation and App Store Connect submission/review responses. |
| Web | HTTPS and supported browser/device matrix; responsiveness, accessibility, performance and security/privacy; offline behavior only where promised. Web hosting has no universal store approval process. |
| PWA | Web checks plus manifest, browser-specific installation criteria and installation tests; test offline behavior when promised. Do not assume all browsers have identical installation or service-worker rules. |
| Desktop | OS and version, distribution channel, package integrity/signing, permissions, accessibility, performance and install/update behavior. Apply a particular store's rules only when that store is a destination. |
| Other supported destinations | New independently versioned profile after authoritative sources, effective dates, supported contexts, evidence methods and accountable owner are identified and reviewed. |

## Verified source observations

The verification date below is the date the linked official source was
retrieved and inspected. Where the page does not expose a publication or
effective date in the inspected content, that field is **unknown**. An
observation is not an activated requirement. Store a source snapshot and its
digest during implementation; none is registered by this document.

| Source and context | Published / effective date | Observation and limits |
| --- | --- | --- |
| [Google Play target API](https://support.google.com/googleplay/android-developer/answer/11926878?hl=en) | Publication unknown; rule effective 2026-08-31. | For new apps and updates the page states Android 16/API 36 or higher; Wear OS and Android Automotive OS use API 35, Android TV and Android XR use API 34. Existing-app availability has separate rules. Check current source, extensions and device context before release. |
| [Google Play Data Safety](https://support.google.com/googleplay/android-developer/answer/10787469?hl=en) | Publication and effective dates unknown. | Declarations include data collected or handled by third-party libraries and SDKs. Actual SDK behavior and account declarations require evidence. |
| [Google Play app content](https://support.google.com/googleplay/android-developer/answer/9859455?hl=en) | Publication and effective dates unknown. | The app-content workflow includes applicable declarations such as ads, access, audience, permissions and ratings. Determine which apply to the product. |
| [Google Play personal-account testing](https://support.google.com/googleplay/android-developer/answer/14151465?hl=en) | Publication unknown; page scopes this rule to personal accounts created after 2023-11-13. | The page specifies a closed test with at least 12 testers opted in continuously for at least 14 days before applying for production access. It is account-specific; eligibility and actual approval must be checked in Play Console. |
| [Apple App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) | Last updated 2026-10-16; publication and effective dates unknown. | Section 2.1 addresses complete submissions and on-device testing; section 2.3 addresses accurate metadata. App review and final acceptance remain Apple's decisions. |
| [Apple third-party SDK requirements](https://developer.apple.com/support/third-party-SDK-requirements/) | Publication and effective dates unknown. | Privacy manifests are required for listed SDKs in the page's specified new-app and update cases; signatures also apply to listed SDKs used as binary dependencies in those cases. Check the current list and submission context. |
| [MDN PWA installation guidance](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable) | Page last modified 2026-12-10; effective date not specified. | Guidance describes manifest and HTTPS or localhost/loopback for installability; installation behavior and criteria vary by browser. This is browser guidance, not a store mandate. |
| [MDN offline guidance](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Offline_and_background_operation) | Page last modified 2026-09-13; effective date not specified. | Service workers can support offline operation; qualify promised behavior, not an assumed universal offline obligation. |
| [W3C WCAG 2.2](https://www.w3.org/TR/2024/REC-WCAG22-20241212/) | W3C Recommendation published 2024-12-12; legal applicability depends on jurisdiction and context. | Use as an accessibility reference where applicable. Internal assessment does not establish legal compliance. |
| [Microsoft Store publishing](https://learn.microsoft.com/en-us/windows/apps/publish/) | Publication and effective dates unknown. | Microsoft describes store submission, certification and release; desktop destinations outside this store need separate applicable sources. |

For each source, record its current version or publication date, effective date
and exceptions at activation. Unknown or stale source details require owner
review; a URL alone is not proof of applicability, policy freshness or
destination approval. See [MAX-STANDARDS lifecycle](max-standards-architecture.md)
and [gate requirements](gate-qualification-requirements.md).
