<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ad8ffb6fcb4429b0c786d160200d132524546d935cbfa0aa97394e9c56a21083 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a0108fd6c2842121696d8ab78b244db1184d6f456b59db4f868dcf598af3d0e0 -->

# Factory implementation roadmap

MAX-FACTORY-AUTH-REFINEMENT-001 proposes a
[Factory-wide authorization lifecycle](architecture/authorization-architecture.md)
and [companion context](architecture/kernel-contracts.md). Validate the full
directive and unresolved authority decisions before implementation; the seven
qualification/completion contracts remain independent. No gate is activated.

<!-- /coderabbit-ai-generated:v1 -->

MAX-FACTORY-AUTH-INTEGRATION-001 adds a proposed
[authorization architecture](architecture/authorization-architecture.md) and
[Kernel contracts](architecture/kernel-contracts.md) to the next Kernel design
handoff. After MAX review and acceptance, implement and test AUTH-0–AUTH-4
enforcement alongside the seven qualification/completion contracts. Test scope,
revocation, expiration, no inferred AUTH-3/AUTH-4, independent task isolation
and traceable protected-action records. This is not production authorization.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:13e2c733cee8379b53a0efbd6b2e2011641137a8468097fdf1a1606c2b5176b4 -->

This sequence is a proposed handoff for MAX-FACTORY-KERNEL-001 after founder
acceptance; no Kernel implementation or publication occurs in this package.

Order 0 below preserves the earlier source investigation as historical. The
Founder now classifies the five items as governing references and directs
closure of the reconciliation issue subject to checks; separate standalone
documents remain unverified. The four reserved policy decisions remain pending.
See the [current report](governance/discovery-reconciliation-report.md).
The Kernel may provide configurable interfaces without choosing those policies.

<!-- /coderabbit-ai-generated:v1 -->

| Order | Deliverable and dependency | Verification before progressing |
| --- | --- | --- |
| 0 | Obtain missing governing documents, confirm ownership/CI access and founder decisions in [technical decisions](technical-decisions.md). | Reconcile contradictions against original text; record approved requirements, exceptions and control owners. |
| 1 | Define versioned Kernel boundaries, identity, product/job linkage, durable lifecycle and authorization. | Contract, persistence, recovery, access-denial and migration/compatibility tests; no automatic external publication. |
| 2 | Implement product repository qualification and evidence register with provenance, integrity and retention. Depends on identity and permissions. | Fixture-based tests for missing ownership, stale records, untrusted evidence, integrity failures and isolation. |
| 3 | Implement versioned MAX-STANDARDS profiles, applicability and policy freshness. Depends on evidence, approved policy ownership and reviewed source snapshots. | Date-bound tests for future, expired, superseded, unknown and changed policies; fail closed for unresolved blocking applicability. |
| 4 | Implement capability-aware planning, BEMAX assignment and authorized specialist execution. Depends on Kernel and profiles. | Test missing/revoked capabilities, bounded retries, replay/recovery and explicit approvals; mock external providers. |
| 5 | Implement independent MAX-QA technical and applicable gameplay evaluations, including human evidence. | Test incomplete, failed, stale and mismatched evidence; confirm no automated proxy certifies enjoyment or satisfaction. |
| 6 | Implement Gate A, delivery manifest and Gate B per destination, consuming immutable evaluation snapshots. | Negative and positive gate tests, authorization boundaries, package integrity and actual destination result handling. |
| 7 | Add approved platform adapters, recurring source monitoring and CI only when access, test fixtures and permissions are available. | Sandbox/provider-specific verification, change review and owner approval before activation; no inferred store acceptance. |

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a54d304adca05619bd7776ddd6b9f495c52eb4def5ead1cb7b93fbb58e3dadf1 -->

The proposed [qualification lifecycle](standards/qualification-lifecycle.md),
[provenance](standards/standards-provenance.md),
[human evidence](standards/human-gameplay-qualification.md), and
[release evidence](standards/release-evidence-integrity.md) refine milestones
2–6. They remain documentation until the Kernel work is authorized.

Every milestone needs explicit contracts, independent tests and traceable
records. Platform or legal thresholds without approved, current evidence stay
unresolved and block affected decisions. See the
[capability matrix](factory-capability-matrix.md) for current status.

<!-- /coderabbit-ai-generated:v1 -->
