"""Smoke test: the package imports cleanly and exposes a version."""

import sentinelops


def test_version_is_set() -> None:
    assert sentinelops.__version__ == "0.1.0"
