"""Classifier factory and sample-size routing."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from lightgbm import LGBMClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC
from xgboost import XGBClassifier

from omics_clf.transforms import DatasetTransform, get_model_scaler


def load_model_catalog(path: Path | None = None) -> dict[str, Any]:
    """Load model definitions and search spaces."""
    from omics_clf.data.paths import configs_dir

    catalog_path = path or configs_dir() / "models" / "catalog.yaml"
    with catalog_path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def models_for_sample_size(n_samples: int, catalog: dict[str, Any] | None = None) -> list[str]:
    """Return model names allowed for a sample size."""
    catalog = catalog or load_model_catalog()
    return [
        name
        for name, spec in catalog.items()
        if n_samples >= int(spec.get("min_samples", 0))
    ]


def build_classifier(model_name: str, params: dict[str, Any], n_classes: int) -> Any:
    """Instantiate a classifier with hyperparameters."""
    if model_name == "elastic_net":
        return LogisticRegression(
            solver="saga",
            max_iter=5000,
            class_weight="balanced",
            random_state=42,
            **params,
        )
    if model_name == "svm":
        svm_params = dict(params)
        if svm_params.get("kernel") != "rbf":
            svm_params.pop("gamma", None)
        return SVC(
            probability=True,
            class_weight="balanced",
            random_state=42,
            **svm_params,
        )
    if model_name == "naive_bayes":
        return GaussianNB()
    if model_name == "random_forest":
        return RandomForestClassifier(
            class_weight="balanced_subsample",
            random_state=42,
            n_jobs=-1,
            **params,
        )
    if model_name == "xgboost":
        objective = "binary:logistic" if n_classes == 2 else "multi:softprob"
        return XGBClassifier(
            objective=objective,
            eval_metric="logloss",
            random_state=42,
            n_jobs=-1,
            **params,
        )
    if model_name == "lightgbm":
        objective = "binary" if n_classes == 2 else "multiclass"
        return LGBMClassifier(
            objective=objective,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
            verbose=-1,
            **params,
        )
    msg = f"Unknown model: {model_name}"
    raise ValueError(msg)


def build_pipeline(
    model_name: str,
    transform_name: str,
    params: dict[str, Any],
    n_classes: int,
    catalog: dict[str, Any] | None = None,
) -> Pipeline:
    """Build a sklearn pipeline with dataset and model transforms."""
    catalog = catalog or load_model_catalog()
    steps: list[tuple[str, Any]] = [
        ("dataset", DatasetTransform(name=transform_name)),
        ("imputer", SimpleImputer(strategy="median")),
    ]
    if catalog[model_name].get("requires_scaling", False):
        steps.append(("scaler", get_model_scaler()))
    steps.append(("clf", build_classifier(model_name, params, n_classes)))
    return Pipeline(steps)
