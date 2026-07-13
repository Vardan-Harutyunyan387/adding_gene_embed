"""MLflow experiment tracking."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import mlflow


def start_run(
    experiment_name: str,
    run_name: str,
    params: dict[str, Any],
    metrics: dict[str, float],
    artifacts: dict[str, Path] | None = None,
) -> None:
    """Log a completed experiment run to MLflow.

    Args:
        experiment_name: MLflow experiment name.
        run_name: Run identifier.
        params: Parameters to log.
        metrics: Metrics to log.
        artifacts: Optional artifact paths to log.
    """
    mlflow.set_experiment(experiment_name)
    with mlflow.start_run(run_name=run_name):
        mlflow.log_params({str(k): str(v) for k, v in params.items()})
        for key, value in metrics.items():
            if value is not None and not (isinstance(value, float) and np_isnan(value)):
                mlflow.log_metric(key, float(value))
        if artifacts:
            for name, path in artifacts.items():
                if path.exists():
                    mlflow.log_artifact(str(path), artifact_path=name)


def np_isnan(value: float) -> bool:
    """Check if a float is NaN without importing numpy at module level."""
    return value != value
