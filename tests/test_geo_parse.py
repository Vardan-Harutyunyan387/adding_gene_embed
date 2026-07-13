"""Tests for GSE94873 GEO parsing."""

from __future__ import annotations

from omics_clf.data.geo_fetch import read_soft_text
from omics_clf.data.geo_parse import parse_gse94873_soft
from omics_clf.data.prepare import fetch_dataset


def test_parse_gse94873_dimensions() -> None:
    """Parsed GSE94873 has 169 genes and 720 samples."""
    soft_path = fetch_dataset("GSE94873")
    expression, samples = parse_gse94873_soft(read_soft_text(soft_path))
    assert expression.shape[0] == 169
    assert expression.shape[1] == 720
    assert len(samples) == 720
    assert "immunotherapy_response" in samples.columns
    assert set(samples["timepoint"].dropna().unique()) == {"pre", "post"}
