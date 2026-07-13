"""Project path helpers."""

from __future__ import annotations

from pathlib import Path


def project_root() -> Path:
    """Return the repository root directory.

    Returns:
        Path to the project root (parent of ``src/``).
    """
    return Path(__file__).resolve().parents[3]


def configs_dir() -> Path:
    """Return the configs directory path."""
    return project_root() / "configs"


def dataset_dir(geo_id: str) -> Path:
    """Return the data directory for a GEO dataset.

    Args:
        geo_id: GEO accession (e.g. ``GSE94873``).

    Returns:
        Path to ``data/datasets/{geo_id}/``.
    """
    return project_root() / "data" / "datasets" / geo_id.lower()


def dataset_raw_dir(geo_id: str) -> Path:
    """Return the raw data directory for a GEO dataset."""
    return dataset_dir(geo_id) / "raw"


def dataset_processed_dir(geo_id: str) -> Path:
    """Return the processed data directory for a GEO dataset."""
    return dataset_dir(geo_id) / "processed"
