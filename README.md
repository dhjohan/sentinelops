# SentinelOps

> Enterprise AI exception-resolution platform for **3-Way PO-to-Invoice Reconciliation & Vendor Onboarding**.

**Status:** 🚧 Under active development.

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

## Quickstart

*Coming soon — see `docs/discovery_brief.md` and the implementation plan.*

## License

[MIT](LICENSE)
