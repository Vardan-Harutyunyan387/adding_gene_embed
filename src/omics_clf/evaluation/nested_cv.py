"""Nested cross-validation with Optuna hyperparameter tuning."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import GroupKFold, StratifiedGroupKFold

from omics_clf.evaluation.metrics import compute_metrics, encode_labels, primary_metric_name
from omics_clf.models.factory import build_pipeline, load_model_catalog, models_for_sample_size
from omics_clf.registry import TaskSpec
from omics_clf.tuning.optuna_search import create_study, suggest_params


@dataclass
class ExperimentResult:
    """Summary of a nested CV experiment."""

    metrics_mean: dict[str, float]
    metrics_std: dict[str, float]
    best_params: dict[str, Any]
    fold_metrics: list[dict[str, float]]


def _make_outer_cv(y: pd.Series, groups: pd.Series, n_splits: int) -> Any:
    """Create outer grouped CV splitter."""
    try:
        return StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=42).split(
            np.zeros(len(y)), y, groups
        )
    except Exception:
        return GroupKFold(n_splits=n_splits).split(np.zeros(len(y)), y, groups)


def _inner_cv_score(
    x_train: pd.DataFrame,
    y_train: np.ndarray,
    groups_train: pd.Series,
    model_name: str,
    transform_name: str,
    n_classes: int,
    n_inner_folds: int,
    task_type: str,
    metric_key: str,
    trial: Any,
    catalog: dict[str, Any],
) -> float:
    """Evaluate one Optuna trial with inner grouped CV."""
    params = suggest_params(trial, model_name, catalog)
    pipeline = build_pipeline(model_name, transform_name, params, n_classes, catalog)
    inner_scores: list[float] = []
    inner_splits = list(_make_outer_cv(pd.Series(y_train), groups_train, n_inner_folds))
    for inner_train, inner_val in inner_splits:
        model = clone(pipeline)
        model.fit(x_train.iloc[inner_train], y_train[inner_train])
        y_proba = model.predict_proba(x_train.iloc[inner_val])
        y_true = y_train[inner_val]
        y_pred = np.argmax(y_proba, axis=1)
        metrics = compute_metrics(y_true, y_pred, y_proba, task_type)
        inner_scores.append(metrics.get(metric_key, metrics.get("balanced_accuracy", 0.0)))
    return float(np.mean(inner_scores))


def _make_objective(
    x_train: pd.DataFrame,
    y_train: np.ndarray,
    groups_train: pd.Series,
    model_name: str,
    transform_name: str,
    n_classes: int,
    n_inner_folds: int,
    task_type: str,
    metric_key: str,
    catalog: dict[str, Any],
) -> Any:
    """Build an Optuna objective for one outer fold."""

    def objective(trial: Any) -> float:
        return _inner_cv_score(
            x_train,
            y_train,
            groups_train,
            model_name,
            transform_name,
            n_classes,
            n_inner_folds,
            task_type,
            metric_key,
            trial,
            catalog,
        )

    return objective


def run_nested_cv(
    task_spec: TaskSpec,
    x: pd.DataFrame,
    y: pd.Series,
    groups: pd.Series,
    model_name: str,
    transform_name: str,
    n_outer_folds: int = 5,
    n_inner_folds: int = 3,
    n_trials: int = 20,
    random_state: int = 42,
) -> ExperimentResult:
    """Run nested grouped CV with Optuna tuning on inner folds.

    Args:
        task_spec: Task specification.
        x: Feature matrix (samples x genes).
        y: Labels.
        groups: Group labels for leak-free splitting.
        model_name: Classifier name.
        transform_name: Dataset transform name.
        n_outer_folds: Outer CV folds.
        n_inner_folds: Inner CV folds for tuning.
        n_trials: Optuna trials per outer fold.
        random_state: Random seed.

    Returns:
        Aggregated experiment results.
    """
    y_enc, encoder = encode_labels(y)
    n_classes = len(encoder.classes_)
    catalog = load_model_catalog()
    metric_key = primary_metric_name(task_spec.task_type, task_spec.metric_primary)

    outer_splits = list(_make_outer_cv(y, groups, n_outer_folds))
    fold_metrics: list[dict[str, float]] = []
    best_params_per_fold: list[dict[str, Any]] = []

    for train_idx, test_idx in outer_splits:
        x_train, x_test = x.iloc[train_idx], x.iloc[test_idx]
        y_train, y_test = y_enc[train_idx], y_enc[test_idx]
        groups_train = groups.iloc[train_idx]

        objective = _make_objective(
            x_train,
            y_train,
            groups_train,
            model_name,
            transform_name,
            n_classes,
            n_inner_folds,
            task_spec.task_type,
            metric_key,
            catalog,
        )

        study = create_study(random_state=random_state)
        study.optimize(objective, n_trials=n_trials, show_progress_bar=False)
        best_params = dict(study.best_params)
        best_params_per_fold.append(best_params)

        final_model = build_pipeline(model_name, transform_name, best_params, n_classes, catalog)
        final_model.fit(x_train, y_train)
        y_proba = final_model.predict_proba(x_test)
        y_pred = np.argmax(y_proba, axis=1)
        fold_metric = compute_metrics(y_test, y_pred, y_proba, task_spec.task_type)
        fold_metrics.append(fold_metric)

    metric_names = fold_metrics[0].keys()
    metrics_mean = {name: float(np.mean([m[name] for m in fold_metrics])) for name in metric_names}
    metrics_std = {name: float(np.std([m[name] for m in fold_metrics])) for name in metric_names}
    return ExperimentResult(
        metrics_mean=metrics_mean,
        metrics_std=metrics_std,
        best_params=best_params_per_fold[-1] if best_params_per_fold else {},
        fold_metrics=fold_metrics,
    )


def available_models_for_task(n_samples: int) -> list[str]:
    """Return model names available for a sample count."""
    return models_for_sample_size(n_samples)
