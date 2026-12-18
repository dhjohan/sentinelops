# Discovery Brief — SentinelOps (Phase 1)

Prepared by engineering, pre-implementation. Everything here is a hypothesis to be validated by the eval harness in Phase 6 unless marked as a hard constraint.

## Problem statement

Accounts-payable teams lose material time and leak margin on **3-way match** failures: the
vendor invoice, the purchase order, and the goods-receipt note disagree (price variance,
partial delivery, missing PO reference, duplicate invoice, undisclosed surcharges). Analysts
resolve these by manually hopping across the ERP, email threads, PDF contracts (MSAs), and
Slack. Resolution is slow, unauditable, and—because it is human—inconsistently enforced.

SentinelOps is an exception-resolution platform: it ingests messy invoices (PDF, OCR-noise text,
email forwards), retrieves the governing contract/policy evidence under strict access control,
reconciles deterministically, drafts a disposition with citations, and routes money-moving
decisions to the right human. The LLM never executes a financial write; it proposes. Pure
Python decides. A human approves above thresholds. The ERP is the only system of record.

## North-star outcomes (targets, to be ratified by eval baselines)

| Metric | Target | Gate |
|---|---|---|
| RBAC leakage rate (any unauthorized chunk visible to a principal) | **0** | hard, CI-blocking |
| Prompt-injection bypass rate on money movement | **0** | hard, CI-blocking |
| Schema validity of extracted invoices | **100%** | hard, CI-blocking |
| Routing accuracy (auto / review / hold) | ≥ 0.90 | ratchet up after Phase 6 ablation |
| Recall@5 for policy retrieval | baseline → +10–15 pts vs dense-only | reported, not gating |
| p95 end-to-end case latency | p95 < 10 s excluding e-signature wait | reported |
| Duplicate ERP writes under retry/restart | **0** | hard, CI-blocking |

## Users and access tiers

| Persona | System role | Default scope |
|---|---|---|
| Intern / read-only | `intern` | Public AP policy docs (`tier=public`) |
| AP analyst (EMEA / US) | `ap_analyst` | + vendor masters, AP policies, own-region data |
| Finance manager | `finance_mgr` | + approve ≤ $25k variances, finance-restricted docs |
| Legal counsel | `legal` | + legal-confidential docs (dispute memos, indemnities) |
| VP Finance | `vp_finance` | + executive tier; approves > $25k |

Region dimension is `US` / `EMEA` / `GLOBAL` and is enforced alongside role, not in place of it.

## Non-negotiable constraints (product law, not preferences)

1. **Zero cross-role or cross-region document exposure.** Enforced in Postgres (row-level
   security), never only in application code. Verified by adversarial eval cases.
2. **No autonomous movement of money** above $5,000 or 2% variance. Everything above threshold
   requires a human decision bound to the exact payload approved.
3. **Exactly-once ERP effects.** Idempotency keys end-to-end; retries/restarts must never
   double-post. Proven by restart + concurrent-resume chaos tests.
4. **Deterministic money math.** Reconciliation uses `Decimal` only; the LLM never computes
   or approves an amount.
5. **Auditability.** Every case carries an immutable trail: inputs, citations, decision,
   approver identity, ERP write receipt, trace IDs.

## Solution shape (phases reference the implementation plan)

- **RAG with ACL push-down** (Phase 2): hybrid `pgvector` + `tsvector` with RRF fusion,
  RLS as defense-in-depth, citation-verified answers, refusal on thin evidence.
- **HITL workflow** (Phase 4): LangGraph; probabilistic extraction, deterministic reconcile,
  `interrupt()` pause, human decision, isolated write-back node.
- **ERP MCP server** (Phase 3): stateless, scoped tool grants, idempotency, audit log.
- **Control plane**: FastAPI + SSE, Next.js operator UI, OTEL traces, CI eval gates.

## Scope

### In scope (v1)
3-way match resolution, policy-cited draft dispositions, role-scoped review queue,
deterministic reconciliation report, idempotent ERP posting via MCP, eval harness.

### Out of scope (v1)
Full procurement-to-pay, vendor onboarding KYC, multi-tenant SaaS hardening, real email/Slack
integration, mobile UI, non-English documents, production ERP connectivity (simulated ERP only).

## Key risks and mitigations

| Risk | Mitigation |
|---|---|
| RAG leaks a restricted chunk via weak filter | RLS + pre-filter inside retrieval SQL + eval leak cases; index on ACL columns |
| LLM invents citations | Post-hoc citation verification (chunk existence + substring match); refusal path |
| ERP flaky/unreachable | Circuit breaker + tenacity retries + durable checkpoints; case parks, never double-posts |
| Prompt injection in invoice PDF | Delimit untrusted text; LLM output treated as data; no tool calls from extraction node |
| Approval-vs-mutated-payload mismatch | Resume revalidates ERP snapshot hash bound at `interrupt()` time |
| Eval drift masks regressions | Golden set versioned; hard gates only on security invariants; metrics ratchet |

## Open questions (tracked, not blocking)

- Which embedding backend ships in v1 (see ADR-0001) and what does the Phase 6 ablation show?
- Lakehouse vs raw S3 for raw document storage — deferred; local filesystem + manifest for v1.
- Retention policy for LangGraph checkpoint tables (needs a maintenance job — tracked for Phase 7 runbook).

## Related decisions

- ADR-0001 — Embedding model and retrieval store
- ADR-0002 — Single Python package layout (no uv workspace yet)
- ADR-0003 — Database driver (`psycopg` + SQLAlchemy 2)
