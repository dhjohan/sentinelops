# ADR-0001: Embedding model and retrieval store

- **Status:** Accepted
- **Date:** 2026-12-19
- **Deciders:** Engineering

## Context

SentinelOps needs dense embeddings for hybrid retrieval (RRF with `tsvector`) inside
PostgreSQL via `pgvector`. The choice interacts with: (a) CI determinism and cost,
(b) `vector(N)` schema width, (c) license posture, (d) demo reliability (no network calls
during demos), and (e) language coverage of the corpus (synthetic English policy docs in v1).

## Decision

**Primary v1 embedder: `BAAI/bge-small-en-v1.5` (384 dimensions), run locally via
`fastembed` as an optional dependency extra (`embeddings`), behind an `Embedder` protocol.**
Unit tests always use a deterministic hash-based fake embedder. A deterministic local
embedder keeps CI free of API keys, keeps `docker compose` self-contained, and is fully
MIT/Apache-2.0 licensed.

- `fastembed` (Apache-2.0) + ONNX runtime (MIT) — no PyTorch in the dependency tree.
- 384 dimensions → `vector(384)` columns; cheaper HNSW builds and storage than 768/1536-d.
- English-only is acceptable for the v1 synthetic corpus; revisit if we onboard EMEA source documents in other languages.

**Explicitly rejected for v1:**

- `text-embedding-3-small` (OpenAI, 1536-dim): introduces a paid, network-dependent
  dependency into the core path and into every CI run; revisit as a Phase 6 ablation row
  (`docs/experiments.md`) if recall plateaus.
- `sentence-transformers` + `BAAI/bge-m3`: multilingual, but pulls PyTorch (multi-GB) into
  the app image and CI; poor fit for a fast, reproducible build.

## Consequences

- Migrations pin 384-dim columns; swapping models later requires a versioned re-embed job
  (store `embedding_model` alongside each chunk row to enable online rebuild).
- `docker compose` and CI must pre-fetch the model on first use or cache it; document the
  cache directory (`~/.cache/fastembed`) and provide an offline failure mode
  (`EMBEDDINGS_REQUIRED=false` for tests).
- Recall@5 may trail a larger API model; we accept this for determinism and zero-key CI,
  and accept the SLA of re-evaluating with `bge-m3`/OpenAI in the Phase 6 ablation.
- License audit stays clean (Apache-2.0/MIT runtime deps).
