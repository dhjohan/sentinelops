## Summary

<!-- What does this PR do and why? Link the tracking issue: Closes #123 -->

## Changes

-

## Verification

Paste the actual output (trimmed) of the commands below, not just checkmarks:

- [ ] `uv sync --locked`
- [ ] `uv run ruff check . && uv run ruff format --check .`
- [ ] `uv run mypy`
- [ ] `uv run pytest`
- [ ] `uv run pip-audit --strict`
- [ ] `gitleaks git .` (or `pre-commit run --all-files`)

## Security checklist

- [ ] No secrets, credentials, or private URLs in this diff (`.env*` files are gitignored)
- [ ] `.env.example` updated if new environment variables were introduced
- [ ] RBAC/authorization impact reviewed, or explicitly "n/a" with a reason
- [ ] Any new dependency checked for license compatibility (MIT/Apache-2.0/BSD/PSF/ISC) and added via `uv add` (lockfile updated)
- [ ] No tests weakened, skipped, or deleted to make CI pass
- [ ] Docs updated (README/AGENTS.md/docs/) if behavior or commands changed
