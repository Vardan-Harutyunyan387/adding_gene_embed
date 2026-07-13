"""Tests for dataset registry loading."""

from __future__ import annotations

from pathlib import Path

from omics_clf.registry import Modality, load_all_dataset_specs, load_dataset_spec


def test_load_gse94873_spec() -> None:
    """GSE94873 spec loads with RT-qPCR modality and four labels."""
    config_dir = Path("configs/datasets")
    spec = load_dataset_spec(config_dir / "gse94873.yaml")
    assert spec.geo_id == "GSE94873"
    assert spec.modality == Modality.RT_QPCR
    assert len(spec.label_columns) == 4
    assert "immunotherapy_response" in spec.label_columns


def test_load_all_dataset_specs() -> None:
    """All five GEO datasets are registered."""
    specs = load_all_dataset_specs(Path("configs/datasets"))
    assert len(specs) == 5
    assert set(specs) == {
        "GSE94873",
        "GSE145281",
        "GSE188737",
        "GSE78220",
        "GSE91061",
    }
