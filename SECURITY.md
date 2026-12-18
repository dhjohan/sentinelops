# Security Policy

## Reporting a vulnerability

**Do not open a public issue or pull request for security vulnerabilities.**

Report privately via GitHub Security Advisories:

<https://github.com/dhjohan/sentinelops/security/advisories/new>

Include, to the extent possible:

- A description of the issue and its impact (data exposure, auth bypass, injection, etc.)
- Steps to reproduce or a proof of concept
- Affected commit/branch, configuration, and environment
- Any suggested remediation

If private reporting is unavailable to you, do **not** fall back to a public issue; wait for the repository owner to re-enable it or reach out via the GitHub profile contact method listed on the repository owner's profile.

## What to expect

- Acknowledgement within 7 days
- Triage and severity assessment within 14 days
- Coordinated disclosure: we will agree on a fix and disclosure timeline with you
- Credit in the advisory if you want it

## Supported versions

This project is pre-1.0. Only the `main` branch receives security fixes. There are no supported release branches yet.

## Scope

- This repository's code, CI/CD configuration, and published artifacts
- SentinelOps handling of secrets, credentials, and access-controlled data paths

Out of scope: vulnerabilities in third-party dependencies (report those upstream; we will also drop a Dependabot/advisory-driven update), and social-engineering attacks against maintainers.

## Secrets

If you discover a committed credential:

1. Report it privately (above) immediately — do not open a PR that merely deletes it.
2. The maintainers will rotate/revoke the credential and purge it from history.
3. CI runs gitleaks on every push and PR to prevent recurrence.

## Safe harbor

Good-faith research that does not degrade service availability, exfiltrate user data, or target data other than to prove impact is welcome and will not be pursued legally.
