<!-- coderabbit-ai-generated:v1 -->

# Independent technical and gameplay qualification

**Status: DOCUMENTED_ONLY.** MAX-QA must produce separate technical/platform and
gameplay/experience evaluations, with separate evidence and accountable
reviewers. A game needs both to pass Gate A. For a non-game product, record an
explicit, reviewed non-applicability rationale; other applicable experience,
accessibility and platform obligations remain in scope.

## Technical and platform assessment

Evaluate compilation and build reproducibility, platform and device
compatibility, security, privacy, accessibility, performance, stability,
network behavior where applicable, store requirements, package signing and
integrity, and dependency and asset provenance. Evidence may include build
logs, declared versions and reproducibility comparison, supported-device
results, security/privacy review, accessibility evaluations, performance
measurements, signed package verification and dependency/asset inventories.
Thresholds and device coverage require approved product/platform profiles.

## Gameplay and experience assessment

Assess control responsiveness, gameplay clarity, difficulty progression,
collision accuracy, player feedback, visual readability, audio quality, balance,
session completion, save/recovery where applicable and accessibility of
gameplay interactions. Include test conditions, product build, platform,
participants' roles/coverage, observations, accessibility needs and review
outcomes. Protect personal information in accordance with approved retention and
consent policy.

Human playtesting evidence is required where applicable; for a game, lack of
applicable human playtesting evidence blocks its gameplay assessment until an
authorized reviewer determines and records applicability. Automated tests
can measure or detect failures but cannot independently establish enjoyment,
fairness or overall player satisfaction. A test suite is not a substitute for
human evidence.

## Evidence and decisions

Each check links a requirement, profile/version, build and test context to
evidence and a reviewer decision. Unknown, stale, missing or failed blocking
evidence blocks the affected gate. Non-applicability requires a reason;
warning handling remains subject to founder-approved policy. See the
[tier and platform matrix](platform-qualification-matrix.md) and
[gate requirements](gate-qualification-requirements.md).
