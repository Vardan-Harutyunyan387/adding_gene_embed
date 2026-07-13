"""Transform catalog helpers."""

from __future__ import annotations

from pathlib import Path

import yaml

from omics_clf.data.paths import configs_dir


def load_transform_catalog(path: Path | None = None) -> dict[str, list[str]]:
    """Load modality-to-transform mapping.

    Args:
        path: Optional catalog path.

    Returns:
        Mapping of modality to allowed transform names.
    """
    catalog_path = path or configs_dir() / "transforms" / "catalog.yaml"
    with catalog_path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def transforms_for_modality(
    modality: str,
    catalog: dict[str, list[str]] | None = None,
) -> list[str]:
    """Return allowed transforms for a modality.

    Args:
        modality: Modality string value.
        catalog: Optional pre-loaded catalog.

    Returns:
        List of transform names.
    """
    catalog = catalog or load_transform_catalog()
    return catalog.get(modality, [])
