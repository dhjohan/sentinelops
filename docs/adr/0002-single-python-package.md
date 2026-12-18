# ADR-0002: Single Python package under `src/sentinelops/` (no uv workspace yet)

- **Status:** Accepted
- **Date:** 2026-12-19
- **Deciders:** Engineering

## Context

The blueprint describes several deployable processes (`api`, `mcp_server`, `legacy_erp`).
Options considered:

1. **Single `src/sentinelops/` package** with module-level boundaries and separate entrypoints.
2. **`uv` workspace** with `services/*` as separate packages each with its own `pyproject.toml`.

## Decision

**Option 1.** Module boundaries inside one distribution:

```
src/sentinelops/
  core/          # config, logging, db engine, correlation middleware
  api/           # FastAPI app, routes
  auth/          # JWT verification, RBAC dependencies  (PR C)
  workflow/      # LangGraph state machine              (Phase 4)
  rag/           # ingestion, retrieval, synthesizer    (Phase 2)
  mcp_server/    # ERP MCP server                       (Phase 3)
  legacy_erp/    # simulated ERP service                (Phase 1)
```

Dependency direction (enforced by import-lint/review): `api → workflow → (rag, mcp_server, core)`;
no module imports a sibling's internals across this boundary. Processes are selected by entrypoint
(`uvicorn sentinelops.api.main:app`, `python -m sentinelops.mcp_server`, ...), not by packaging.

## Why not a workspace today

- No independent release cadence: all components ship together in one demoable product.
- A shared schema (checkpoints, audit tables, RLS) crosses every service; splitting packaging
  forces either a published internal package or fragile editable installs.
- One lockfile keeps `pip-audit`, Dependabot, and license audit simple and exhaustive.

## Consequences

- One `uv.lock` covers everything; service-level dependency heaviness (e.g. heavy MCP SDK)
  is tolerated rather than isolated. If a service later needs an independent release cadence
  or a conflicting dependency tree, revisit this ADR — the module boundaries above are drawn
  to make the extraction mechanical.
- Import-direction violations are caught by review; add `import-linter` to CI if it becomes a problem.
- `AGENTS.md` and README are updated to describe this layout; the earlier `services/` sketch in the
  blueprint is superseded by this decision.
