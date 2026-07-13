"""Load processed data for a classification task."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from omics_clf.data.paths import project_root
from omics_clf.registry import TaskSpec, load_task_spec


def load_task_data(
    task_spec: TaskSpec,
    root: Path | None = None,
) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    """Load expression matrix and labels for a task.

    Args:
        task_spec: Task configuration.
        root: Optional project root.

    Returns:
        Tuple of (X samples x genes, y labels, groups for GroupKFold).
    """
    base = root if root is not None else project_root()
    geo_id = task_spec.geo_id.upper()
    processed = base / "data" / "datasets" / geo_id.lower() / "processed"

    expression = pd.read_parquet(processed / "expression.parquet")
    samples = pd.read_parquet(processed / "samples.parquet")

    for filt in task_spec.sample_filters:
        samples = samples[samples[filt.column] == filt.value]

    if task_spec.drop_na_labels:
        samples = samples.dropna(subset=[task_spec.label_column])

    aligned = expression[samples.index]
    x = aligned.T
    y = samples[task_spec.label_column]
    groups = samples[task_spec.group_column]
    return x, y, groups


def load_task_from_config(
    geo_id: str,
    task_id: str,
    root: Path | None = None,
) -> tuple[TaskSpec, pd.DataFrame, pd.Series, pd.Series]:
    """Load task spec and data from config paths.

    Args:
        geo_id: GEO accession.
        task_id: Task identifier.
        root: Optional project root.

    Returns:
        Tuple of task spec, X, y, and group labels.
    """
    base = root if root is not None else project_root()
    task_path = base / "configs" / "tasks" / geo_id.lower() / f"{task_id}.yaml"
    task_spec = load_task_spec(task_path)
    x, y, groups = load_task_data(task_spec, root=base)
    return task_spec, x, y, groups
