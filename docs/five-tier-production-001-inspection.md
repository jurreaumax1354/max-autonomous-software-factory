<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:e3a891cad535d0aa11309b482c7f82f414906a91455a3b69a80cc9d85b78d7f6 -->

# Five-tier production — baseline inspection

The accepted start revision was `6739fec88da6d9883b970dfc5fef54b79d1429cb`,
which was also the clean checkout HEAD on the existing task branch. The prior
E2E-004–007 milestones remain ancestors.

| Surface inspected | Reusable baseline | Gap addressed or preserved |
| --- | --- | --- |
| [Factory runtime](../src/factory/runtime/local.py), [permission boundary](../src/factory/runtime/authorization.py) | One typed objective, scoped stage graph, pre-action authorization, bounded repair, dependency isolation and audit | Keep the graph and provider boundary; add repeatable archive bytes and local command timing. |
| [Scaffolds](../src/factory/runtime/scaffolds.py), [readiness catalog](../src/factory/runtime/readiness.py) | Five explicit Python CLI entries: converter, progress log, motion lab, relay, pose replay | Add five versioned candidates. Preserve and test the original keys. |
| [Kernel designs](architecture/kernel-contracts.md), [standards](standards/max-standards-architecture.md) | Shared qualification and completion designs | Retain all seven contracts. Existing local qualification and standards designs do not certify operational controls or compliance. |
| [Distribution evaluator](../src/factory/runtime/distribution.py), [gate standards](standards/gate-qualification-requirements.md) | Gate A checks the tested package; Gate B has independent verified destination requirements | Keep Gate B closed without approved destination evidence; no submission. |
| [Repository test example](../tests/test_tier_scaffolds.py), [developer setup](../README.md) | Standard library unittest suite; Git and Python 3.11+ | No repository CI workflow was present at the baseline. Add tier behavior, isolation, reproducibility and integrated run checks. |
| [Tier gap matrix](e2e-007-tier-qualification.md), [dependency closure](e2e-007-dependency-closure.md) | Source-backed nonproduction prerequisites | No approved Portal, BEEMAX, ICV, destination, device or production connections were available for this package. |

Each tier had an isolated detached worktree. T2, T3 and T5 were developed by
separate workers while T1, T4 and shared integration proceeded in separate
file scopes. The shared runtime, registry and tests that enumerate catalog
entries were integrated in the primary checkout after the tier contracts were
set. This avoids concurrent changes to the authorization, artifacts and
readiness boundaries.


<!-- /coderabbit-ai-generated:v1 -->
