<!-- coderabbit-ai-generated:v1 -->

# Five-tier production — qualification matrix

The evidence runner creates 11 result records per tier with qualification
version and date, tier, product/project/job, environment, procedure, result,
evidence path and SHA-256, limitations and unresolved approval dependencies.
Run it with a new output directory:

```sh
PYTHONPATH=src python3 -m tools.five_tier_qualification /path/to/new-output
```

| Dimension | T1 Micro | T2 Standard | T3 Advanced | T4 Connected | T5 Enterprise / Immersive |
| --- | --- | --- | --- | --- | --- |
| Implementation | Implemented: queue and budget | Implemented: progression and SQLite | Implemented: headless scenes | Implemented: local sessions | Implemented: offline replay |
| Execution | Executable CLI | Executable CLI | Executable headless CLI | Executable socket-pair CLI | Executable offline CLI |
| Functional correctness | Locally tested: ordering and filtering | Locally tested: stable level transitions | Locally tested: assets, motion and collision | Locally tested: concurrent state updates | Locally tested: interpolation and scenarios |
| Reliability | Locally tested: repeated input and build | Locally tested: checkpoint restore and repeat build | Locally tested: deterministic frames and repeat build | Locally tested: disconnect, timeout and retry via new pair | Locally tested: one replay retry and repeat build |
| Security | Locally tested: bounded permission and invalid queue | Locally tested: bounded permission and incompatible saves | Locally tested: bounded permission and invalid assets | Locally tested: bounded permission, session and message rejection | Locally tested: bounded permission, role and pose validation |
| Performance | Partial: process duration | Partial: process duration | Partial: process and headless simulation timing | Partial: local process duration | Partial: process and offline replay timing |
| Packaging | Rebuilt and verified | Rebuilt and verified | Rebuilt and verified | Rebuilt and verified | Rebuilt and verified |
| Platform | Blocked: target compatibility | Blocked: UI, save and device scope | Blocked: render engine/GPU | Blocked: network, identity and load environment | Blocked: XR/enterprise environment |
| Gameplay / experience | Not applicable to this technical fixture | Blocked: human progression and accessibility | Blocked: evaluation on rendered target | Not applicable to this technical fixture | Blocked: actual comfort and accessibility |
| Gate A | Pass: local fixture | Pass: local fixture | Pass: local fixture | Pass: local fixture | Pass: local fixture |
| Gate B | Blocked | Blocked | Blocked | Blocked | Blocked |

`NOT_IMPLEMENTED` means the required capability is absent from the evaluated
scope. `IMPLEMENTED` records the presence of code. `EXECUTABLE` requires an
actual run. `LOCALLY_TESTED` requires a local test result.
`PARTIALLY_QUALIFIED` records evidence for only part of a requirement.
`QUALIFIED` requires all applicable evidence; no production capability was
given that state. `BLOCKED` identifies missing evidence or dependencies.
`NOT_APPLICABLE` is scoped to the synthetic objective. These are assessment
states and do not promote catalog maturity.

Timing includes process startup where applicable. It supplies no performance
threshold approval or production comparison. Local Gate A applies to one
tested manifest; it supplies no implication about human experience, external
platform qualification, permissions or Gate B. See
[completion evidence standards](standards/gate-qualification-requirements.md)
and [human evaluation requirements](standards/human-gameplay-qualification.md).
