"""Run a classification experiment."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from omics_clf.data.paths import project_root
from omics_clf.data.task_data import load_task_from_config
from omics_clf.evaluation import run_nested_cv, start_run
from omics_clf.registry import load_dataset_spec
from omics_clf.transforms import transforms_for_modality


def run_experiment(
    dataset: str,
    task: str,
    experiment: str,
    models: list[str],
    transforms: list[str] | None = None,
    n_outer_folds: int = 5,
    optuna_trials: int = 20,
    root: Path | None = None,
) -> list[dict]:
    """Run nested CV experiments and log to MLflow.

    Args:
        dataset: GEO accession.
        task: Task id.
        experiment: MLflow experiment name.
        models: Model names to evaluate.
        transforms: Transform names; defaults to modality catalog.
        n_outer_folds: Outer CV folds.
        optuna_trials: Optuna trials per outer fold.
        root: Optional project root.

    Returns:
        List of result summaries.
    """
    base = root or project_root()
    task_spec, x, y, groups = load_task_from_config(dataset, task, root=base)
    dataset_spec = load_dataset_spec(base / "configs" / "datasets" / f"{dataset.lower()}.yaml")
    transform_list = transforms or transforms_for_modality(dataset_spec.modality.value)
    if not transform_list:
        transform_list = dataset_spec.allowed_transforms

    summaries: list[dict] = []
    for model_name in models:
        for transform_name in transform_list:
            result = run_nested_cv(
                task_spec=task_spec,
                x=x,
                y=y,
                groups=groups,
                model_name=model_name,
                transform_name=transform_name,
                n_outer_folds=n_outer_folds,
                n_trials=optuna_trials,
            )
            run_name = f"{dataset}/{task}/{transform_name}/{model_name}"
            params = {
                "dataset": dataset,
                "task": task,
                "model": model_name,
                "transform": transform_name,
                "n_samples": len(y),
                "n_features": x.shape[1],
                "best_params": json.dumps(result.best_params),
            }
            metrics = {f"{k}_mean": v for k, v in result.metrics_mean.items()}
            metrics.update({f"{k}_std": v for k, v in result.metrics_std.items()})
            card = base / "data" / "datasets" / dataset.lower() / "dataset_card.yaml"
            artifacts = {"dataset_card": card} if card.exists() else None
            start_run(experiment, run_name, params, metrics, artifacts=artifacts)
            summaries.append({"run_name": run_name, **metrics})
    return summaries


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for experiment runs."""
    parser = argparse.ArgumentParser(description="Run omics classification experiment.")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--task", required=True)
    parser.add_argument("--experiment", default="exp1_normalization")
    parser.add_argument("--models", required=True, help="Comma-separated model names")
    parser.add_argument("--transforms", default=None, help="Comma-separated transform names")
    parser.add_argument("--n-outer-folds", type=int, default=5)
    parser.add_argument("--optuna-trials", type=int, default=20)
    args = parser.parse_args(argv)

    models = [m.strip() for m in args.models.split(",") if m.strip()]
    transforms = (
        [t.strip() for t in args.transforms.split(",") if t.strip()]
        if args.transforms
        else None
    )
    try:
        summaries = run_experiment(
            dataset=args.dataset,
            task=args.task,
            experiment=args.experiment,
            models=models,
            transforms=transforms,
            n_outer_folds=args.n_outer_folds,
            optuna_trials=args.optuna_trials,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"experiment failed: {exc}", file=sys.stderr)
        return 1

    for summary in summaries:
        print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
