"""GEO fetch, parse, and dataset preparation."""

from omics_clf.data.geo_fetch import download_geo_soft, read_soft_text, series_ftp_dir
from omics_clf.data.geo_parse import build_patient_table, parse_gse94873_soft
from omics_clf.data.paths import (
    configs_dir,
    dataset_dir,
    dataset_processed_dir,
    dataset_raw_dir,
    project_root,
)
from omics_clf.data.prepare import fetch_dataset, prepare_dataset, write_dataset_card

__all__ = [
    "build_patient_table",
    "configs_dir",
    "dataset_dir",
    "dataset_processed_dir",
    "dataset_raw_dir",
    "download_geo_soft",
    "fetch_dataset",
    "parse_gse94873_soft",
    "prepare_dataset",
    "project_root",
    "read_soft_text",
    "series_ftp_dir",
    "write_dataset_card",
]
