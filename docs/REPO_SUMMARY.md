# omics-clf — repo summary

**Purpose:** Leak-free multi-dataset omics classification (Optuna + MLflow).  
**Python:** 3.12 | **Package manager:** uv | **Status:** Full pipeline implemented — GSE94873 end-to-end benchmark ready

## Layout

- `src/omics_clf/registry/` — `DatasetSpec`, `TaskSpec`, YAML loaders
- `src/omics_clf/data/` — GEO fetch/parse/prepare, task data loading, dataset stubs
- `src/omics_clf/transforms/` — modality-aware `DatasetTransform` + catalog
- `src/omics_clf/models/` — classifier factory, sample-size routing, pipelines
- `src/omics_clf/tuning/` — Optuna search spaces
- `src/omics_clf/evaluation/` — nested grouped CV, metrics, MLflow tracking
- `src/omics_clf/embeddings/` — Experiment 2 stub (`TranscriptEmbedder`)
- `configs/` — datasets, tasks, transforms, models, experiments
- `scripts/` — `fetch_dataset.py`, `prepare_dataset.py`, `run_experiment.py`
- `docs/PROGRESS.md` — linear work log

## Datasets

| GEO ID | Modality | Status |
|--------|----------|--------|
| GSE94873 | RT-qPCR | ready (169 genes, 720 samples) |
| GSE145281 | Bulk RNA-seq | stub card |
| GSE188737 | scRNA-seq | stub card |
| GSE78220 | Bulk RNA-seq | stub card |
| GSE91061 | Bulk RNA-seq | stub card |

## Run

```bash
source .venv/bin/activate
uv run python scripts/fetch_dataset.py --geo GSE94873
uv run python scripts/prepare_dataset.py --geo GSE94873
uv run python scripts/run_experiment.py \
  --dataset GSE94873 --task response \
  --experiment exp1_normalization \
  --models elastic_net,svm,random_forest \
  --transforms delta_ct,neg_delta_ct,zscore \
  --n-outer-folds 5 --optuna-trials 20
```

MLflow UI: `mlflow ui` (runs under `./mlruns/`)

## GSE94873 tasks

- `response` — binary RECIST responder (pre-treatment, n=360)
- `survival_12m` — binary 1-year survival
- `cancer_stage` — multiclass stage
- `diarrhea_grade` — ordinal toxicity proxy
