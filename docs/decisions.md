<!-- coderabbit-ai-generated:v1 -->

# Decisions and unresolved dependencies

## Decisions

- The repository had no existing files, branches, commits, stack or architecture
  when inspected. Python 3.11+ and the standard library provide typed
  dataclasses, protocols, JSON configuration and unittest without dependencies.
- Code resides under `src/factory/` so the boundaries are importable as one
  package. No empty shared utility directory is created before a utility exists.
- No workflow is configured: GitHub Actions permissions were inaccessible
  during repository qualification, and this package does not publish changes.
  Run the documented local test command instead.
- Configuration is passed explicitly as a path and environment mapping; nothing
  reads credentials or loads environment variables at import time.
- This commit establishes interfaces and configuration validation only. No
  external integrations, executors, lifecycle engine, repair execution,
  product manufacture, deployments or distribution are implemented.

## Open decisions for discovery

- Define authoritative lifecycle transitions, persistence and recovery.
- Specify tier selection, stage composition and capability matching.
- Define BEMAX/ICV role semantics, authorization, evidence retention and
  privacy requirements.
- Specify repair limits and enforcement, qualification criteria, Gate A and
  Gate B evidence and distribution authorization.
- Define delivery package schema, artifact integrity, platform adapters,
  deployment targets and operational security controls.
- Confirm GitHub integration access, branch protection and CI permissions
  before enabling automation or publishing changes.
