<!-- coderabbit-ai-generated:v1 -->

# E2E-006 operational qualification

Baseline: `b85d906e842d86bb2a18b657544612027c897069`.
**PARTIAL**: independent local qualification checks advanced; the operational
test did not run. No owner approval or new connection was supplied.
Read-only discovery and catalog preparation ran concurrently with local CLI
qualification and Gate B work in separate file scopes.

| Workstream | Verdict | Evidence and owner action |
| --- | --- | --- |
| A — Operational authorization | BLOCKED | Upstream Portal remains at `ce6db3fe13bb40dea03a7717b33733520214f553`. The Portal environment owner and authorized Governor must provide isolated host, issuer/audience and approved procedure for issue, expiry, revocation and audit of local-only, zero-spend grants scoped to the exact job, project, principal, executor, action and workspace. No named appointee or grant supplied. Portal product-level authorization cannot be converted into Factory action grants. |
| B — BEEMAX | BLOCKED | Existing Portal command and project handoff source confirmed; the latter starts Portal's own Factory actor. BEEMAX and Portal environment owners must provide approved nonproduction host and a versioned handoff to this Factory with Governor decision, job correlation, idempotency and result readback. No actual command executed. |
| C — ICV Mesh | BLOCKED | Registry and private service binding exist in Portal. ICVS operator and environment owner must approve isolated binding and local executor with service identity; Governor must approve a synthetic assignment for an actual eligible ICV and correlated evidence. No private access or generic worker substituted. |
| D — Implementation Control | PARTIAL | [Founder decision brief](e2e-006-catalog-authority.md) describes the existing catalog, auditability, synchronization and owner choices. Founder designation or an existing shared registry owner/interface is still required. |
| E — Production engine qualification | PARTIAL | Five new independent artifact-level checks cover the existing CLI scaffolds. Runtime scaffolds unchanged; production engines and device qualification remain outstanding. |
| F — Gate B | PARTIAL | Validator rejects malformed scope before reading evidence and keeps the exact validated release and submission context, required outcome and validity window. Local tests verify scope/package and outcome matching. A destination owner must approve a sandbox, trusted evidence adapter, release/profile scope and synthetic correlation and completion procedure; none supplied. |

See [owner-controlled provider procedures](e2e-005-provider-prerequisites.md)
for pinned implementation details and the approved-grant inputs still needed.

## Tier evidence and engine candidates

Python CLI remains the only target exercised here. The independent tests use
the delivered archives and verify behavior beyond the scaffold's acceptance
vectors. Godot is an evaluation candidate for interactive tiers, not an
approved or installed provider. Select and pin the engine and toolchain
before an integration; qualify any export only on its approved targets.

| Tier | Actual additional local evidence | Engine / infrastructure still needed |
| --- | --- | --- |
| Micro | Fractional negative temperature input and affine increments on the converter archive. | Keep Python for this CLI. Games or UI releases need an approved frontend or game engine, target inputs and device/export tests. |
| Standard | State survives three separate advances, remains isolated between directories and passes SQLite integrity check. | SQLite covers the local example; a real product needs versioned save/migration tests and target UI/accessibility and store constraints. |
| Advanced | XYZ movement invariants, ground clamp, and terminal vertical velocity through step 60. | Evaluate Godot for rendering/physics with assets, export templates, GPU/device frame budget and stability tests. |
| Connected | Six concurrent local socket-pair sessions return the correct response independently. | Evaluate Godot ENet for game networking; need approved local server/client environments, authoritative sync, reconnection, load/security and multiplayer testing. No listener or remote networking ran here. |
| Enterprise / Immersive | Offline pose interpolation preserves continuity across a keyframe and at trace endpoints. | Evaluate Godot OpenXR with a compatible runtime and actual hardware; need comfort, tracking and device evidence. Enterprise reliability and scale need their own approved environments and requirements. |

Engine planning sources: [Godot export templates](https://github.com/godotengine/godot-docs/blob/master/tutorials/export/exporting_projects.rst),
[high-level multiplayer](https://docs.godotengine.org/en/stable/tutorials/networking/high_level_multiplayer.html),
and [XR setup](https://github.com/godotengine/godot-docs/blob/master/tutorials/xr/setting_up_xr.rst).

## Integrated test status

No operational job ID or lifecycle evidence exists for this package. The
five CLI builds were local fixtures in isolated directories, with up to three
build workers; local Gate A passed on those artifacts. Gate B has no trusted
destination observation, so no operational Gate B pass. Scripted tests cover
the evaluator only. A validated observation applies to one release scope and
time window; it cannot provide publication authority. Packaging, submission,
acceptance and publication remain distinct.

Once owners approve connections, reconcile the command, grant, assignment,
artifact, release digest and destination receipt to the same synthetic run.
Test expiry/revocation and out-of-scope denial using that environment before
claiming operational qualification. Do not initiate any production activity.
