"""Fail if any installed distribution uses a denied (strong copyleft) license.

Project is MIT. Denied: AGPL and GPL (any version). LGPL is allowed.
Reads installed distributions' metadata, so run inside the project venv
(e.g. `uv run python scripts/check_licenses.py`).
"""

import re
import sys
from importlib import metadata

DENY = [
    re.compile(r"AGPL", re.IGNORECASE),  # any Affero GPL
    re.compile(r"GNU Affero", re.IGNORECASE),
    re.compile(r"(?<![A-Z])GPL\s*[- ]?\s*[23]", re.IGNORECASE),  # GPL-2/GPL-3/GPLv3, not LGPL/AGPL
    re.compile(r"GNU General Public License", re.IGNORECASE),  # full name, not "Lesser"
]


def license_strings(dist: metadata.Distribution) -> str:
    md = dist.metadata
    parts = [
        md.get("License-Expression") or "",
        md.get("License") or "",
        " ".join(md.get_all("License-File") or []),
        " ".join(md.get_all("Classifier") or []),
    ]
    return " | ".join(parts)


def main() -> int:
    dists = list(metadata.distributions())
    denied: list[str] = []
    for dist in sorted(dists, key=lambda d: (d.metadata["Name"] or "").lower()):
        blob = license_strings(dist)
        for rx in DENY:
            if rx.search(blob):
                name = dist.metadata.get("Name")
                denied.append(f"{name} {dist.version}: matched {rx.pattern!r} in {blob!r}")
                break
    if denied:
        print("License check FAILED (denied licenses found):", file=sys.stderr)
        for line in denied:
            print(f"  - {line}", file=sys.stderr)
        return 1
    print(f"License check OK: no denied licenses across {len(dists)} distributions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
