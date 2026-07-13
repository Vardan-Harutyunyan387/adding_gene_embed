# Progress log

Linear record of completed work. Newest entry at the bottom.

## 2026-07-14 — uv project scaffold + repo layout (todo: uv-init, Phase 1 & 3)

- Initialized uv + Python 3.12, pyproject.toml, ruff/pytest config
- Created empty `src/omics_clf/` package tree and `configs/` directories
- Added `README.md`, `docs/REPO_SUMMARY.md`, and smoke test
- Files: `pyproject.toml`, `.python-version`, `.gitignore`, `src/`, `configs/`, `tests/`, `docs/`
- Verify: `uv pip install -e ".[dev]"` then `uv run pytest` and `uv run ruff check src tests`

## 2026-07-14 — Cursor rules (todo: cursor-rules, Phase 2)

- Added adapted rules from awesome-cursorrules under `.cursor/rules/`
- `commit-and-docs.mdc` set to `alwaysApply: true` (PROGRESS + REPO_SUMMARY before every commit)
- Also added: `omics-classification.mdc`, `automl-hpo.mdc`, `python-best-practices.mdc`, `ml-workflow.mdc`, `pandas-sklearn.mdc`
- Files: `.cursor/rules/*.mdc`, `docs/REPO_SUMMARY.md`
- Verify: rules visible in Cursor; `docs/REPO_SUMMARY.md` lists `.cursor/rules/`

## 2026-07-14 — Dataset registry (todo: registry, Phase 4)

- Implemented `DatasetSpec`, `LabelSpec`, `TaskSpec`, and `Modality` in `src/omics_clf/registry/`
- Added YAML configs for GSE94873, GSE145281, GSE188737, GSE78220, GSE91061
- Files: `src/omics_clf/registry/`, `configs/datasets/*.yaml`, `tests/test_registry.py`
- Verify: `uv run pytest tests/test_registry.py`

## 2026-07-14 — GSE94873 fetch and prepare (todo: fetch-gse94873)

- Built GEO SOFT download + GSE94873 parser (platform gene map, delta-CT expression)
- Wrote `expression.parquet`, `samples.parquet`, `patients.parquet`, `dataset_card.yaml`
- Files: `src/omics_clf/data/`, `scripts/fetch_dataset.py`, `scripts/prepare_dataset.py`
- Verify: `uv run python scripts/prepare_dataset.py --geo GSE94873`

## 2026-07-14 — Task configs (todo: task-configs)

- Added GSE94873 tasks: response, survival_12m, cancer_stage, diarrhea_grade
- Files: `configs/tasks/gse94873/*.yaml`, `src/omics_clf/data/task_data.py`
- Verify: `load_task_from_config('GSE94873', 'response')` returns n=360 pre-treatment samples

## 2026-07-14 — Transforms and model catalogs (todo: transforms)

- Implemented `DatasetTransform` sklearn transformer and `configs/transforms/catalog.yaml`
- Added `configs/models/catalog.yaml` with Optuna search spaces
- Files: `src/omics_clf/transforms/`, `configs/transforms/`, `configs/models/`
- Verify: `build_pipeline('elastic_net', 'delta_ct', {...}, 2)` fits GSE94873 data

## 2026-07-14 — Models, Optuna nested CV, MLflow (todos: models-optuna, mlflow)

- Model factory with sample-size routing and median imputation in pipeline
- Nested `StratifiedGroupKFold` + Optuna inner tuning
- MLflow logging via `evaluation/tracking.py`
- Files: `src/omics_clf/models/`, `tuning/`, `evaluation/`, `tests/test_leakage.py`
- Verify: `uv run pytest tests/test_leakage.py`

## 2026-07-14 — End-to-end experiment (todo: e2e-run)

- Wired `scripts/run_experiment.py` with dataset/task/model/transform CLI
- Ran GSE94873 response benchmark (elastic_net, svm × delta_ct, neg_delta_ct)
- MLflow experiment `exp1_normalization` created under `mlruns/`
- Verify: `uv run python scripts/run_experiment.py --dataset GSE94873 --task response --models elastic_net --transforms delta_ct --n-outer-folds 3 --optuna-trials 3`

## 2026-07-14 — Other dataset stubs (todo: other-datasets)

- Added `src/omics_clf/data/stubs.py` and stub `dataset_card.yaml` for GSE145281, GSE78220, GSE91061, GSE188737
- Verify: `uv run python -c "from omics_clf.data.stubs import prepare_stubs; prepare_stubs()"`

## 2026-07-14 — Embeddings experiment stub (todo: exp2-stub)

- Added `TranscriptEmbedder`, `NullTranscriptEmbedder`, `EmbeddingConcatTransform`
- Added `configs/experiments/exp2_embeddings.yaml`
- Files: `src/omics_clf/embeddings/`
- Verify: import `omics_clf.embeddings`
