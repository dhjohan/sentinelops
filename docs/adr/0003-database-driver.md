# ADR-0003: Database access — psycopg 3 + SQLAlchemy 2 (no asyncpg)

- **Status:** Accepted
- **Date:** 2026-12-19
- **Deciders:** Engineering

## Context

SentinelOps needs Postgres for app data, RLS-protected retrieval tables, and LangGraph
checkpoints. Two driver candidates were evaluated:

| | `psycopg[binary]` (3.x) | `asyncpg` |
|---|---|---|
| License | LGPL-3.0-only | Apache-2.0 |
| LangGraph checkpoints | **Required** (`langgraph-checkpoint-postgres` depends on `psycopg>=3.2`, `psycopg-pool`) | Not supported |
| SQLAlchemy 2 support | First-class, sync + async (`postgresql+psycopg`) | Async only |
| Alembic migrations | Sync, zero adapter glue | Needs sync bridge (psycopg2 or different URL) |
| One URL everywhere | `postgresql+psycopg://...` everywhere | Split sync/async URLs |

## Decision

**Use `psycopg[binary]` + `psycopg-pool` via SQLAlchemy 2.x.**

- FastAPI endpoints use `create_async_engine("postgresql+psycopg://...")`.
- Alembic runs sync against the same URL scheme.
- Checkpoints, migrations, and app queries share one driver, one pool family, one URL format.
- LGPL-3.0 is dynamically linked via `psycopg[binary]`; acceptable for this MIT project and
  already tolerated by `scripts/check_licenses.py`. Distribution as a container image with
  the driver unmodified keeps LGPL obligations minimal; keep source notices intact.
- Windows note: async psycopg requires the `SelectorEventLoop`; on Linux (CI/containers) the
  default is fine. Do not pin Windows-specific loop policy into shared code paths.

## Consequences

- No `asyncpg` in the tree; two drivers would otherwise drift (pool behavior, type
  adaptation, `SET LOCAL` semantics) and complicate the RLS transaction story, which relies
  on `SET LOCAL` inside explicit transactions.
- If profiling later shows psycopg as a hot path, revisit with measured evidence, not preference.
