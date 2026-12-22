<!-- coderabbit-ai-generated:v1 -->

# Factory foundation architecture

This repository defines vocabulary and interfaces for one factory. A project's
tier determines a composable plan; tiers share stage and orchestration
contracts, not separate factories.

## Boundaries

- `factory.core`: typed factory, project and job identifiers; product tier;
  lifecycle vocabulary; non-secret configuration loading and validation.
- `factory.pipelines`: stages, plans, planner and orchestrator interfaces.
  Micro, Standard, Advanced, Connected and Enterprise/Immersive are represented
  by the five `ProductionTier` values.
- `factory.intelligence`: BEMAX assignment, capability registry, specialized
  roles, task execution, evidence and report contracts.
- `factory.quality`: requirements, test, build and security check results;
  repair budget, permission decisions and audit record interfaces.
- `factory.delivery`: delivery package, artifact and release manifest, gate
  decisions and platform adapter contracts.

Dependencies point from delivery and quality to shared core and evidence
contracts, and from pipelines and intelligence to core. These are Python
protocols and immutable data records, not a running factory. Identifier types
are static typing aids; callers must validate untrusted inputs before use.

## Lifecycle and gates

Lifecycle states are vocabulary only: legal transitions, persistence, retries
and recovery are not implemented. Gate A is `PRODUCT_COMPLETE`; Gate B is
`DISTRIBUTION_COMPLETE`. A product may be complete without distribution being
complete. A gate decision records its own evidence; this foundation does not
evaluate gates or authorize distribution.

## Safety and configuration boundaries

The loader requires exactly `factory_id` and `max_repair_attempts` in the
JSON baseline. Explicit environment overrides take precedence and are
validated. The default repair budget is zero; no repair executor or policy
enforcement exists yet. `PermissionBoundary` and `AuditSink` describe
where future authorization and recording must be implemented. Contracts do
not themselves enforce access, verify evidence, prevent secret disclosure, or
execute any checks. Do not treat them as operational security controls.

`ProductDeliveryPackage` and `ReleaseManifest` describe artifact references;
their storage, integrity verification, version policy and platform-specific
distribution remain future work. External providers and executors are not
implemented.
