"""Evaluation metrics for classification tasks."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    f1_score,
    roc_auc_score,
)
from sklearn.preprocessing import LabelEncoder


def encode_labels(y: Any) -> tuple[np.ndarray, LabelEncoder]:
    """Encode labels to integers for sklearn metrics.

    Args:
        y: Raw labels.

    Returns:
        Encoded labels and fitted encoder.
    """
    encoder = LabelEncoder()
    encoded = encoder.fit_transform(y)
    return encoded, encoder


def compute_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_proba: np.ndarray | None,
    task_type: str,
) -> dict[str, float]:
    """Compute classification metrics for a fold.

    Args:
        y_true: True encoded labels.
        y_pred: Predicted labels.
        y_proba: Predicted probabilities (optional).
        task_type: ``binary`` or ``multiclass``.

    Returns:
        Dictionary of metric name to value.
    """
    metrics: dict[str, float] = {
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
        "f1_macro": float(f1_score(y_true, y_pred, average="macro")),
    }
    if y_proba is None:
        return metrics
    n_classes = len(np.unique(y_true))
    if n_classes == 2:
        metrics["roc_auc"] = float(roc_auc_score(y_true, y_proba[:, 1]))
        metrics["average_precision"] = float(average_precision_score(y_true, y_proba[:, 1]))
    else:
        metrics["roc_auc_ovr"] = float(
            roc_auc_score(y_true, y_proba, multi_class="ovr", average="macro")
        )
    return metrics


def primary_metric_name(task_type: str, metric_primary: str | None = None) -> str:
    """Resolve the primary metric key for a task."""
    if metric_primary:
        return metric_primary
    return "roc_auc" if task_type == "binary" else "balanced_accuracy"
