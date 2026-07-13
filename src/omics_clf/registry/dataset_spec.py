"""Dataset and task specification models."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field


class Modality(StrEnum):
    """Supported omics data modalities."""

    BULK_RNASEQ = "bulk_rnaseq"
    RT_QPCR = "rt_qpcr"
    SCRNA_SEQ = "scrna_seq"


class LabelSpec(BaseModel):
    """Metadata column usable as a classification label."""

    column: str
    task_type: Literal["binary", "multiclass", "ordinal"]
    description: str = ""
    positive_class: str | int | None = None
    classes: list[str] | None = None
    drop_na: bool = False


class DatasetSpec(BaseModel):
    """Static registry entry for a GEO dataset."""

    geo_id: str
    modality: Modality
    tissue: str
    n_samples: int
    n_patients: int | None = None
    patient_id_column: str
    expression_unit: str
    allowed_transforms: list[str]
    label_columns: dict[str, LabelSpec]
    notes: str = ""
    fetch_status: Literal["planned", "stub", "ready"] = "planned"


class SampleFilter(BaseModel):
    """Equality filter applied to sample metadata before modeling."""

    column: str
    value: str | int | float | bool


class TaskSpec(BaseModel):
    """Classification task definition for a dataset."""

    task_id: str
    geo_id: str
    label_column: str
    task_type: Literal["binary", "multiclass", "ordinal"]
    sample_filters: list[SampleFilter] = Field(default_factory=list)
    group_column: str = "patient_id"
    drop_na_labels: bool = True
    metric_primary: str = "roc_auc"
    description: str = ""


def load_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML file into a dictionary.

    Args:
        path: Path to the YAML file.

    Returns:
        Parsed YAML content.
    """
    with path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def load_dataset_spec(path: Path) -> DatasetSpec:
    """Load a dataset specification from YAML.

    Args:
        path: Path to a dataset YAML config.

    Returns:
        Validated DatasetSpec instance.
    """
    data = load_yaml(path)
    return DatasetSpec.model_validate(data)


def load_task_spec(path: Path) -> TaskSpec:
    """Load a task specification from YAML.

    Args:
        path: Path to a task YAML config.

    Returns:
        Validated TaskSpec instance.
    """
    data = load_yaml(path)
    return TaskSpec.model_validate(data)


def list_dataset_configs(config_dir: Path) -> list[Path]:
    """List dataset YAML files in a config directory.

    Args:
        config_dir: Directory containing dataset YAML files.

    Returns:
        Sorted list of YAML file paths.
    """
    return sorted(config_dir.glob("*.yaml"))


def load_all_dataset_specs(config_dir: Path) -> dict[str, DatasetSpec]:
    """Load all dataset specs from a directory.

    Args:
        config_dir: Directory containing dataset YAML files.

    Returns:
        Mapping of geo_id to DatasetSpec.
    """
    specs: dict[str, DatasetSpec] = {}
    for path in list_dataset_configs(config_dir):
        spec = load_dataset_spec(path)
        specs[spec.geo_id] = spec
    return specs
