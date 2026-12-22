<!-- coderabbit-ai-generated:v1 -->

# Factory capability matrix

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:78e3551a2d89bb41acc2d47fcc1299839da9d7d6bfb46f596f6d249785929a2c -->

Status is assessed against base commit
`472df2eaa3c0f049c9d386d4e0ade44c4abe73b8` plus this documentation.
IMPLEMENTED means the stated limited behavior is implemented, not the whole
capability. PARTIALLY_IMPLEMENTED means only part or interface exists.
DOCUMENTED_ONLY means design exists here with no implementation. MISSING means
neither an implementation nor sufficient design exists. BLOCKED means necessary
source, access or evidence is unavailable. REQUIRES_FOUNDER_DECISION means the
design needs an authorized policy choice before implementation.

The reconciliation row below records the earlier audit's historical status.
The Founder now designates five governing references and directs closure of
that issue subject to checks; standalone-document status remains unverified.
See the [current report](governance/discovery-reconciliation-report.md).
Other capability and policy statuses are not changed by that direction.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f22d0478a5b081ba0908dc007edf3b0c15ff2c6ac510aabbe4b7e6d92d8e48f8 -->

| Capability | Status | Interface / specification / tests / enforcement / operational evidence |
| --- | --- | --- |
| Config loading and override validation | IMPLEMENTED | `core/config.py`; `tests/test_config.py`; rejects invalid loader inputs. Local tests only. |
| Identity, product classification and lifecycle | PARTIALLY_IMPLEMENTED | `core/models.py` types/enums; basic record tests. No identity validation, transition engine or persistence. |
| Bounded repair | PARTIALLY_IMPLEMENTED | `RepairPolicy` validates a non-negative budget; config defaults to zero and tests cover invalid values. No execution or limit enforcement. |
| Tier planning and orchestration | PARTIALLY_IMPLEMENTED | `pipelines/contracts.py` Protocols and plan record; composition test. No planner, plans or orchestrator. |
| BEMAX, ICV registry and task execution | PARTIALLY_IMPLEMENTED | `intelligence/contracts.py` Protocols; no actual registry, capability verification, assignment, executors or operational tests. |
| Evidence and reports | PARTIALLY_IMPLEMENTED | Evidence and report records/sinks; no provenance, durable register, verification or retention. |
| MAX-QA and independent quality systems | PARTIALLY_IMPLEMENTED | Qualifier and check results exist; systems, check runners and evidence review are documented only; no quality enforcement. |
| Security, privacy and permissions | PARTIALLY_IMPLEMENTED | PermissionBoundary and AuditSink are interfaces only; no operational security controls or verified platform evidence. |
| MAX-STANDARDS registry, policies and profiles | DOCUMENTED_ONLY | [Design](standards/max-standards-architecture.md); no registry, change detection, enforcement or automated tests. |
| Platform, build, asset and store qualification | DOCUMENTED_ONLY | [Platform matrix](standards/platform-qualification-matrix.md); no live profiles, checks, adapters or compliance evidence. |
| Gameplay and human playtesting | DOCUMENTED_ONLY | [Gameplay design](standards/gameplay-qualification.md); no playtests or qualification. |
| Product repository qualification | DOCUMENTED_ONLY | [Record](standards/repository-qualification.md); no provisioning, access inspection or enforcement. |
| Delivery, Gate A and Gate B | PARTIALLY_IMPLEMENTED | Delivery records and protocols plus distinct-gate test; [criteria](standards/gate-qualification-requirements.md) documented; no enforcement, release or destination evidence. |
| Platform change detection and stale policy response | DOCUMENTED_ONLY | [Policy lifecycle](standards/max-standards-architecture.md); no monitor or scheduled checks. |
| Factory Kernel | MISSING | No durable execution engine, lifecycle transition enforcement, event store or recovery implementation. |
| Provenance, execution lifecycle and release evidence integrity | DOCUMENTED_ONLY | [Provenance](standards/standards-provenance.md), [lifecycle](standards/qualification-lifecycle.md), [human gameplay](standards/human-gameplay-qualification.md), and [release evidence](standards/release-evidence-integrity.md); no enforcement, registry or operational evidence. |
| Original architecture/doctrine reconciliation | BLOCKED | Referenced source documents absent; supplied Revision 2 and 2.1 requirements reconciled only. |
| Metrics, waivers, exceptions and thresholds | REQUIRES_FOUNDER_DECISION | No authorized limits, approval roles, expiry intervals or waiver rules supplied. |
| Repository administration and CI | BLOCKED | Prior qualification returned integration HTTP 403 for Actions and administration; no new access evidence or configured CI. |

<!-- /coderabbit-ai-generated:v1 -->

## Scope note

A future design must provide actual validation, integration tests, durable
execution, authorization checks and operational evidence. A type, protocol,
document or passing unit test is not a platform certificate or operational
control.
