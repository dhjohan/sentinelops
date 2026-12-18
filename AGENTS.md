# AGENTS.md

Guidance for AI agents (and humans) contributing to this repository.
Public repo: **everything you commit is public** — never include secrets, private URLs, or personal data.

## What this is

SentinelOps: an enterprise AI exception-resolution platform for 3-way PO-to-invoice
reconciliation. Python backend (uv + src layout), Next.js frontend (planned),
PostgreSQL (pgvector + tsvector + RLS) data plane.

## Commands (run from repo root)

```bash
uv sync --locked                              # install exactly what's in uv.lock (CI uses this)
docker compose -f infra/docker-compose.yml up -d db   # start Postgres + pgvector (needs Docker)
uv run alembic -c infra/alembic.ini upgrade head       # apply DB migrations
uv run pytest -m "not integration"            # unit tests (fast, no external services)
uv run pytest -m integration                  # integration tests (requires DATABASE_URL / running db)
uv run ruff check .                           # lint
uv run ruff format .                          # format (use --check in CI)
uv run mypy                                   # strict type-check of src/
uv run pip-audit                              # dependency vulnerability audit
pre-commit install                            # one-time: local gitleaks + hygiene hooks
```

All of the above must pass before a change is done (see Definition of Done).

## Layout and boundaries

- `src/sentinelops/` — application code (src layout). `tests/` mirrors it.
- `data/raw_corpus/`, `evals/output/` — generated artifacts; never commit, never hand-edit.
- `infra/` — docker-compose and SQL migrations (append-only; never rewrite an applied migration).
- `src/sentinelops/` — single package (ADR-0002): `core/`, `api/`, `auth/`, `workflow/`, `rag/`, `mcp_server/`, `legacy_erp/`.
  Dependency direction: `api → workflow → (rag, mcp_server) → core`. Never import another module's internals across this boundary.
- `frontend/` — Next.js app (planned). No secrets in client bundles; server-only env vars stay server-only.
- Database is the single system of record for vectors, FTS, permissions (RLS), checkpoints, and audit logs. Do not add a second store without an ADR in `docs/`.

## Hard rules

- **Don't** commit `.env`, credentials, certs, or tokens → **instead** use `.env.example` placeholders → **because** the repo is public and git history is forever.
- **Don't** use `--no-verify`, `git push --force`, `--amend` on pushed commits, or unsigned pushes to `main` → fix forward or branch.
- **Don't** add `# type: ignore`, `# noqa`, `eslint-disable`, `@ts-ignore` without a one-line justification comment → unexplained suppressions rot silently.
- **Don't** swallow exceptions (`except Exception: pass`, bare `catch {}`) → handle, log with context, or re-raise → silent failure corrupts reconciliation audits.
- **Don't** weaken tests, thresholds, or CI gates to get green → fix the root cause → gaming gates defeats the eval harness.
- **Don't** add a dependency casually → check license (MIT/Apache-2.0/BSD/PSF/ISC compatible), maintenance activity, and run `uv add` so `uv.lock` updates → supply-chain hygiene.
- **Don't** hand-edit `uv.lock`; change `pyproject.toml` and re-lock.
- **Don't** pass raw LLM output into pricing, RBAC, or ERP writes → validate with Pydantic; financial math uses `Decimal` only; writes go through idempotency-keyed MCP tools.
- **Don't** put RLS-equivalent filtering only in application code → DB policies are the enforcement layer (defense in depth).

## Git and PR workflow

- Never commit to `main`. Branches: `feat/…`, `fix/…`, `chore/…`, `sec/…`, `docs/…`, `ci/…`.
- One logical change per branch/PR. Run `git status` and `git diff` before staging; stage explicit paths, not `git add -A`.
- Conventional Commits: `feat:`, `fix:`, `chore:`, `ci:`, `docs:`, `sec:` — one coherent change per commit.
- CI runs on every PR: ruff (lint+format), mypy (strict), pytest (3.12/3.13), pip-audit + license audit, gitleaks. Green CI is required to merge.
- Repo is public: keep PR descriptions and commit messages free of internal hostnames, IPs, and credentials.

## Definition of Done (every PR)

1. `uv sync --locked` reproduces the environment; `uv.lock` committed if deps changed.
2. `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy`, `uv run pytest`, `uv run pip-audit` all pass.
3. `gitleaks git .` clean; no secrets introduced (CI enforces this too).
4. New behavior has tests; existing tests not weakened.
5. Docs (README / this file / `docs/`) updated if commands, layout, or contracts change.

## Notes for agents

- Ask before destructive actions (force-push, history rewrite, deleting files outside your task).
- Prefer small, reviewable PRs. If a task spans phases, split it and say so.
- This file is the single source of truth for agent guidance. Keep tool-specific files out.
