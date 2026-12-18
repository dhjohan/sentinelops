# Authentication & Authorization

> **Demo-only token vending.** The `/auth/demo-token` endpoint exists solely to power the
> operator UI role switcher in local development. It is **disabled by default**
> (`ENABLE_DEMO_TOKEN_ISSUER=false`) and refuses to start with a weak or placeholder
> `JWT_SECRET`. Never enable it in a deployed environment.

## Token contract

SentinelOps uses short-lived HS256 JWTs. Claims:

| Claim | Type | Notes |
|---|---|---|
| `sub` | string | Subject identifier (user or service identity) |
| `roles` | string[] | Any of `intern`, `ap_analyst`, `finance_mgr`, `legal`, `vp_finance` |
| `regions` | string[] | Any of `US`, `EMEA`, `GLOBAL` |
| `scopes` | string[] | `erp:read`, `erp:write`, `policy:read` |
| `iss` | string | Issuer (`sentinelops-demo` in dev) |
| `aud` | string | Audience (`sentinelops-api` for the control plane) |
| `iat` / `exp` | int | Issued-at / expiry (15-minute TTL for demo tokens) |

Verification enforces: signature (HS256 only — the algorithm is never taken from the token
header), issuer, audience, and expiry. Unknown roles, regions, or scopes are rejected.

## Scopes and the write boundary

- Human/demo tokens are issued **read-only** (`erp:read`, `policy:read`).
- `erp:write` is reserved for the workflow service identity and is **never** minted by the
  demo issuer. ERP write tools must reject any token lacking `erp:write` and must validate
  the audience is the ERP MCP service, not the human control plane.

## RBAC

- `get_principal` dependency verifies the bearer token and returns a `Principal`.
- `require_roles(...)` dependency enforces that the principal holds at least one required
  role, otherwise `403`.
- Region scoping is enforced alongside role at the data layer (Postgres RLS), not here.

## Key rotation

- Development uses a single HS256 secret from `JWT_SECRET`.
- Production should move to RS256/JWKS with a real identity provider; the verification path
  is isolated in `sentinelops.auth.tokens` so the swap is local.

## Local usage

```bash
# Enable the demo issuer with a strong secret, then mint a token:
export ENABLE_DEMO_TOKEN_ISSUER=true
export JWT_SECRET=$(openssl rand -hex 32)

curl -s -X POST http://localhost:8000/auth/demo-token \
  -H 'Content-Type: application/json' \
  -d '{"sub":"analyst-1","roles":["ap_analyst"],"regions":["EMEA"]}'
```
