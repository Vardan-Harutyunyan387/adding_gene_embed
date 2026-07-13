"""Stub dataset preparation for GEO accessions without parsers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from omics_clf.data.paths import project_root
from omics_clf.registry import load_dataset_spec

STUB_DATASETS = ["GSE145281", "GSE78220", "GSE91061", "GSE188737"]


def write_stub_dataset_card(geo_id: str, root: Path | None = None) -> Path:
    """Write a stub dataset card from registry metadata only.

    Args:
        geo_id: GEO accession.
        root: Optional project root.

    Returns:
        Path to the written dataset card.
    """
    base = root or project_root()
    spec = load_dataset_spec(base / "configs" / "datasets" / f"{geo_id.lower()}.yaml")
    card: dict[str, Any] = {
        "geo_id": geo_id,
        "modality": spec.modality.value,
        "tissue": spec.tissue,
        "expression_unit": spec.expression_unit,
        "n_samples": spec.n_samples,
        "n_patients": spec.n_patients,
        "fetch_status": "stub",
        "notes": spec.notes,
        "label_columns": list(spec.label_columns.keys()),
    }
    out_dir = base / "data" / "datasets" / geo_id.lower()
    out_dir.mkdir(parents=True, exist_ok=True)
    card_path = out_dir / "dataset_card.yaml"
    with card_path.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(card, handle, sort_keys=False)
    return card_path


def prepare_stubs(root: Path | None = None) -> dict[str, Path]:
    """Write stub dataset cards for registered datasets without parsers.

    Args:
        root: Optional project root.

    Returns:
        Mapping of geo_id to dataset card path.
    """
    return {geo_id: write_stub_dataset_card(geo_id, root=root) for geo_id in STUB_DATASETS}
