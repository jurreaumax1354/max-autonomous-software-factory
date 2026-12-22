<!-- coderabbit-ai-generated:v1 -->

# Five-tier production — outstanding dependencies

The previous [owner and approval register](e2e-007-dependency-closure.md)
remains in effect. The local exercise uses the existing synthetic fixture.
MAX operational authorization remains an existing capability awaiting an
approved nonproduction binding to this Factory. No operational authority is
inferred from local checks.

| Tier or shared dependency | Responsible role | Needed evidence to advance |
| --- | --- | --- |
| T1 target compatibility | Product and platform owner | Select operating systems or devices and approve install, upgrade and responsiveness tests for the packaged product. |
| T2 interface, accessibility and saves | Product owner, platform lab and QA | Approve progression/save rules, supported devices and assistive technologies; require human playtesting on the intended build. |
| T3 rendering and performance | Product owner, engine maintainer and GPU environment owner | Pin a compatible renderer, device/driver matrix and export tooling. Run scene visuals, frame and memory measures on approved targets. |
| T4 real connected services | Network, identity and security environment owners | Approve isolated host, identity, traffic, persistent-state and load scope; show authenticated synchronization, failover, reconnect and defense results. |
| T5 XR/enterprise | Device and enterprise environment owners with QA | Approve hardware and runtime, scenario reference, scale/topology and consented evaluation. Record device interaction, performance, comfort and enterprise recovery, as applicable. |
| A1–C1 — operational execution | Portal/Governor, BEEMAX and ICVS owners | Supply the isolated host and scoped grant, handoff identity and correlation, and approved private binding with attributable evidence as specified in the [provider packet](e2e-007-provider-approval.md). |
| D1 — Implementation Control authority | MAX Founder | Designate local catalog scope or approved shared registry with named owner, versioned interface and reconciliation rules. No synchronization activated. |
| F1–F3 — Gate B | MAX Founder, destination owner and AUTH-4 authority | Select an approved sandbox and trusted verifier. Approve any submission separately, and obtain an attributable status for the exact artifact per the [Gate B packet](e2e-007-gate-b-approval.md). |

The product owner and QA must tie acceptance criteria to each build and
applicable [platform profiles](standards/platform-qualification-matrix.md).
The product, gameplay, platform and distribution evidence domains remain
distinct. These dependencies do not authorize spending, binding invocation
or production operations.
