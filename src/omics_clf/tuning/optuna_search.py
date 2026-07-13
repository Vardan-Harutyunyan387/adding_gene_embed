"""Optuna hyperparameter search helpers."""

from __future__ import annotations

from typing import Any

import optuna
from optuna.trial import Trial

from omics_clf.models.factory import load_model_catalog


def suggest_params(
    trial: Trial,
    model_name: str,
    catalog: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Suggest hyperparameters for a model from the catalog search space.

    Args:
        trial: Optuna trial.
        model_name: Model identifier.
        catalog: Optional model catalog.

    Returns:
        Dictionary of suggested hyperparameters.
    """
    catalog = catalog or load_model_catalog()
    spec = catalog[model_name]
    params: dict[str, Any] = {}
    for param_name, space in spec.get("params", {}).items():
        space_type = space["type"]
        if space_type == "loguniform":
            params[param_name] = trial.suggest_float(
                param_name, float(space["low"]), float(space["high"]), log=True
            )
        elif space_type == "uniform":
            params[param_name] = trial.suggest_float(
                param_name, float(space["low"]), float(space["high"])
            )
        elif space_type == "int":
            params[param_name] = trial.suggest_int(
                param_name, int(space["low"]), int(space["high"])
            )
        elif space_type == "categorical":
            params[param_name] = trial.suggest_categorical(param_name, space["choices"])
    if model_name == "svm" and params.get("kernel") != "rbf":
        params.pop("gamma", None)
    return params


def create_study(random_state: int = 42) -> optuna.Study:
    """Create an Optuna study for inner CV tuning.

    Args:
        random_state: Random seed.

    Returns:
        Configured Optuna study.
    """
    sampler = optuna.samplers.TPESampler(seed=random_state)
    return optuna.create_study(direction="maximize", sampler=sampler)
