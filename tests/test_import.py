"""Smoke tests for project scaffold."""

from __future__ import annotations

import omics_clf


def test_package_version() -> None:
    """Verify the package is importable and exposes a version string."""
    assert omics_clf.__version__ == "0.1.0"
