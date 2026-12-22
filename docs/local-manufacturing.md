<!-- coderabbit-ai-generated:v1 -->

# Bounded local manufacturing and implementation inventory

Run from the Factory checkout with Python 3.11+ and Git:

```sh
mkdir -p /tmp/max-synthetic-jobs
PYTHONPATH=src python3 -m tools.synthetic_factory /tmp/max-synthetic-jobs
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The exercise uses one fixed synthetic temperature converter, an intentionally
incorrect initial output, and a repair budget of one. It initializes a local
Git workspace, builds a Python zip application, runs acceptance cases, repairs
the defect, reruns the build and cases, and evaluates local completion against
the verified delivery manifest. Inspect `report.json`, `audit.jsonl`,
`manifest.json` and `HANDOFF.txt` in the printed job directory.
The output directory must be controlled by the caller; this runtime does not
sandbox untrusted plugins or external writers.

## Implementation control inventory

| Component | Evidence and maturity boundary |
| --- | --- |
| Local control plane | `runtime/local.py` v1 connects objective intake, explicit tier selection and compatibility checking, a fixed dependency plan, fresh workspace, stage execution, repair, evidence, and delivery. IMPLEMENTED with behavior tests; general decomposition, parallel scheduling, durable restart and component replacement are not qualified. |
| Authorization | Founder reports an existing operational capability. The checkout exposes `PermissionBoundary`; the runtime consults it with local actor/action/workspace before each handler. The exercise uses a synthetic test double. Real operational provider connection and AUTH-0–AUTH-4 integration are BLOCKED pending an approved local binding and grant evidence; no production permission is inferred. |
| BEMAX / ICV | Existing protocols remain. The local coordinator emits `TaskAssignment` records for fixed handler identities. IMPLEMENTED for this trusted local fixture; operational BEMAX and independent ICV identity, delegation and supervision are unverified. |
| Production tiers and scaffolds | The five tiers persist. Registry entry `unit-converter@1` is IMPLEMENTED for Micro and local Python only. Unknown or incompatible scaffolds block. Standard, Advanced, Connected and Enterprise/Immersive production engines and other platform targets are unavailable in this checkout. Registry lookup is not operational certification. |
| Quality and recovery | Local fixture tests exercise functional behavior, build, repair ceiling and dependency isolation. Lifecycle qualification, platform standards, gameplay/human evidence, broader security and compatibility qualification and the seven shared contracts remain design or interface gaps. |
| Artifact and gates | Generates source, asset, executable, a SHA-256 manifest and handoff. Local Gate A is limited to the synthetic CLI criteria. Gate B is not satisfied. No remote registry, destination adapter, deployment or publication is exercised. |
| Audit | Each handler gets an authorization record and execution result; append-only use and digest evidence are local. File digests detect changed content against trusted references; the files are not a tamper-proof audit store. |

The local registry carries version, tier, target and maturity. Dependencies are
explicit in the stage graph, and the job audit provides verification evidence.
No automatic promotion to QUALIFIED or OPERATIONAL occurs. A broader inventory
with persisted last verification, replacement/rollback and the full maturity
lifecycle remains outstanding; the scaffold can be selected only if the version
is present and compatible. Revert the local milestone to roll back this runtime.

## Accepted baseline and outstanding work

DISC-CLOSE-002 remains the qualification-contract map. AUTH-INTEGRATION-001 and
AUTH-REFINEMENT-001 remain the authorization design references; the local binding
does not replace them or settle Founder decisions. IMPLEMENTATION-CONTROL-001
was referenced by the work request but no separately labeled implementation or
work package was found in the inspected Git history. The operating interfaces,
approved scaffold catalog, qualified tools and release controls are still
needed for an all-tier operational exercise.
