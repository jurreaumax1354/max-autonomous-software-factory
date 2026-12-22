<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:8f610757506c65dd5fc0764539ac4708574feb1238d87c30f6b4427e5985e69f -->

# Architecture reconciliation

**Current interpretation:** MAX-FACTORY-DISC-CLOSE-002 designates the five
items as governing architectural references and directs closure of the
reconciliation issue subject to checks. Their standalone-document status and
full texts remain unverified. The earlier blocked status below is retained as
the historical baseline assessment, not the current closure condition. See the
[current reconciliation](governance/discovery-reconciliation-report.md).

<!-- /coderabbit-ai-generated:v1 -->

Baseline: local commit `472df2eaa3c0f049c9d386d4e0ade44c4abe73b8`.
This is a design and gap assessment, not a claim that the Factory operates or
complies with external policy. The founder's Revision 2 request supplies the
available architecture requirements. The named Unified Multi-Tier Production
Architecture, Tier-1 industrial workflow, MAX-FACTORY-REPOSITORY-001,
MAX-FACTORY-STANDARDS-001, and Cross-Platform Architecture & Standards Audit
were not present in the checkout or supplied as documents. Reconciliation
against their complete text is **BLOCKED** until the originals are supplied;
requirements specific to those documents cannot be inferred from their titles.

## Existing foundation

| Area | Baseline evidence | Actual state |
| --- | --- | --- |
| Identity and tiers | `src/factory/core/models.py` | Factory, project and job ID typing aids, Project and Job records, five tier and lifecycle enums; no runtime identity validation or persistence. |
| Configuration and repair | `src/factory/core/config.py`, `config/factory.json`, `src/factory/quality/contracts.py` | Validated file and explicit environment overrides; default repair budget zero; RepairPolicy rejects invalid budgets. No repair execution or enforcement. |
| Coordination and pipelines | `src/factory/intelligence/contracts.py`, `src/factory/pipelines/contracts.py` | Protocols and records only; no registry, controller, role executors, scheduler or tier plans. |
| Quality and security | `src/factory/quality/contracts.py` | CheckResult, Qualifier, PermissionBoundary and AuditSink contracts; no actual checks, access control, audit store or evidence verification. |
| Delivery | `src/factory/delivery/contracts.py` | Artifact and release records, two gate names and adapter protocols; no gate enforcement, package validation or publication. |
| Tests | `tests/test_config.py`, `tests/test_contracts.py` | Configuration and limited vocabulary/record tests; not evidence of production behavior or platform qualification. |

Interfaces alone do not provide operational security controls.

## Reconciled architecture

One Factory composes stages for Micro, Standard, Advanced, Connected and
Enterprise/Immersive products. MAX-STANDARDS is shared by every tier, not a
sixth tier or a separate factory, and does not replace MAX-QA or confer
legal/regulatory compliance. MAX-QA evaluates technical and gameplay evidence
independently. A gate consumes evidence-backed decisions and enforces the
requested outcome. See the [capability matrix](factory-capability-matrix.md),
[MAX-STANDARDS design](standards/max-standards-architecture.md) and
[gate requirements](standards/gate-qualification-requirements.md).

Target Tier-1 workflow from available instructions: intake and identity →
new product repository and initial job → scope and applicable requirements →
composed plan → authorized production → technical and, when applicable,
gameplay checks → evidence and Gate A → destination preparation and authorized
submission → actual destination outcomes and Gate B. The full Tier-1 industrial
workflow remains unverified until its source is provided.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:068494bd2b43e1a7416bcab2ce847a523fb656da67f7b7d72bbd5bc22ebdffc0 -->

Revision 2.1 adds [standards provenance](standards/standards-provenance.md),
[qualification execution](standards/qualification-lifecycle.md),
[human gameplay evidence](standards/human-gameplay-qualification.md) and
[release evidence integrity](standards/release-evidence-integrity.md). These
refinements preserve the original scope; they remain design only.

The platform snapshots in the [qualification matrix](standards/platform-qualification-matrix.md)
are research evidence as of their check date, not permanent executable rules.
Existing Python APIs and schemas are unchanged. The future architecture must
bridge their limited fields through an approved compatibility decision.

<!-- /coderabbit-ai-generated:v1 -->
