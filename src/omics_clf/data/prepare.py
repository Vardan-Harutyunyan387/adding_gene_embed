"""Prepare processed dataset artifacts."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from omics_clf.data.geo_fetch import download_geo_soft, read_soft_text
from omics_clf.data.geo_parse import build_patient_table, parse_gse94873_soft
from omics_clf.data.paths import (
    project_root,
)
from omics_clf.registry import load_dataset_spec

PARSER_REGISTRY = {
    "GSE94873": parse_gse94873_soft,
}


def _resolve_root(root: Path | None) -> Path:
    """Return project root, using default when not provided."""
    return root if root is not None else project_root()


def fetch_dataset(geo_id: str, root: Path | None = None) -> Path:
    """Download raw GEO files for a dataset.

    Args:
        geo_id: GEO accession.
        root: Optional project root override.

    Returns:
        Path to the downloaded SOFT gzip file.
    """
    geo_id = geo_id.upper()
    base = _resolve_root(root)
    raw_dir = base / "data" / "datasets" / geo_id.lower() / "raw"
    output_path = raw_dir / f"{geo_id}_family.soft.gz"
    if output_path.exists():
        return output_path
    return download_geo_soft(geo_id, output_path)


def write_dataset_card(
    geo_id: str,
    expression: pd.DataFrame,
    samples: pd.DataFrame,
    patients: pd.DataFrame,
    root: Path | None = None,
) -> Path:
    """Write a human-readable dataset card YAML.

    Args:
        geo_id: GEO accession.
        expression: Expression matrix.
        samples: Sample metadata.
        patients: Patient metadata.
        root: Optional project root.

    Returns:
        Path to the written dataset card.
    """
    base = _resolve_root(root)
    spec = load_dataset_spec(base / "configs" / "datasets" / f"{geo_id.lower()}.yaml")

    label_distributions: dict[str, Any] = {}
    for label_name, label_spec in spec.label_columns.items():
        col = label_spec.column
        if col in patients.columns:
            series = patients[col]
        elif col in samples.columns:
            series = samples[col]
        else:
            continue
        label_distributions[label_name] = {
            str(key): int(value) for key, value in series.value_counts(dropna=False).items()
        }

    card: dict[str, Any] = {
        "geo_id": geo_id,
        "modality": spec.modality.value,
        "tissue": spec.tissue,
        "expression_unit": spec.expression_unit,
        "n_genes": int(expression.shape[0]),
        "n_samples": int(samples.shape[0]),
        "n_patients": int(patients.shape[0]),
        "notes": spec.notes,
        "label_distributions": label_distributions,
        "timepoint_counts": {
            str(key): int(value)
            for key, value in samples.get("timepoint", pd.Series(dtype=str))
            .value_counts(dropna=False)
            .items()
        },
    }

    card_path = base / "data" / "datasets" / geo_id.lower() / "dataset_card.yaml"
    card_path.parent.mkdir(parents=True, exist_ok=True)
    with card_path.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(card, handle, sort_keys=False)
    return card_path


def prepare_dataset(geo_id: str, root: Path | None = None) -> dict[str, Path]:
    """Parse raw GEO data and write processed parquet files.

    Args:
        geo_id: GEO accession.
        root: Optional project root override.

    Returns:
        Mapping of artifact names to output paths.
    """
    geo_id = geo_id.upper()
    if geo_id not in PARSER_REGISTRY:
        msg = f"No parser registered for {geo_id}"
        raise NotImplementedError(msg)

    base = _resolve_root(root)
    raw_path = fetch_dataset(geo_id, root=base)
    soft_text = read_soft_text(raw_path)

    parser = PARSER_REGISTRY[geo_id]
    expression, samples = parser(soft_text)
    patients = build_patient_table(samples)

    processed_dir = base / "data" / "datasets" / geo_id.lower() / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    expression_path = processed_dir / "expression.parquet"
    samples_path = processed_dir / "samples.parquet"
    patients_path = processed_dir / "patients.parquet"
    expression.to_parquet(expression_path)
    samples.to_parquet(samples_path)
    patients.to_parquet(patients_path)

    card_path = write_dataset_card(geo_id, expression, samples, patients, root=base)
    return {
        "expression": expression_path,
        "samples": samples_path,
        "patients": patients_path,
        "dataset_card": card_path,
    }
