# SentinelOps

[![ci](https://github.com/dhjohan/sentinelops/actions/workflows/ci.yml/badge.svg)](https://github.com/dhjohan/sentinelops/actions/workflows/ci.yml)

> Enterprise AI exception-resolution platform for **3-Way PO-to-Invoice Reconciliation & Vendor Onboarding**.

**Status:** Early development — see the implementation roadmap in the project tracker.

## What is SentinelOps?

SentinelOps triages failed vendor invoices — price variances, partial deliveries,
missing POs, duplicate invoices — by combining:

- **Permission-aware hybrid RAG** (PostgreSQL `pgvector` + `tsvector` RRF fusion with
  Row-Level Security pre-filtering) across MSAs, finance policies, legal memos, and
  Slack threads with per-role/per-region access tiers.
- **Durable human-in-the-loop workflows** (LangGraph + `PostgresSaver` + `interrupt()`)
  that keep probabilistic LLM extraction strictly separated from deterministic
  3-way reconciliation math.
- **A stateless MCP server** bridging a flaky legacy ERP with idempotent, audited
  read/write tool scopes.
- **A CI/CD evaluation harness** (golden-set scorecard gating RBAC leaks, routing
  accuracy, citation fidelity, and prompt-injection resistance).

## Development

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12+. Docker is only needed to run the
local database and integration tests.

```bash
uv sync --locked                                            # install dependencies
docker compose -f infra/docker-compose.yml up -d db         # start Postgres + pgvector
uv run alembic -c infra/alembic.ini upgrade head            # apply migrations
uv run uvicorn sentinelops.api.main:app --reload            # run the API
uv run pytest -m "not integration"                          # unit tests
uv run pytest -m integration                                # integration tests (needs running db)
uv run ruff check .                                         # lint
uv run mypy                                                 # type-check
```

See [AGENTS.md](AGENTS.md) for the full command list and contribution rules.
Bug reports and feature requests: open a GitHub issue. Security vulnerabilities:
see [SECURITY.md](SECURITY.md) — **never** report them in public issues.

## License

[MIT](LICENSE)
