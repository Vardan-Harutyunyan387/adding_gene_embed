# omics-clf — repo summary

**Purpose:** Leak-free multi-dataset omics classification (Optuna + MLflow).  
**Python:** 3.12 | **Package manager:** uv | **Status:** Phase 3 complete — project scaffold only

## Layout

- `src/omics_clf/` — Python library (empty package stubs)
  - `registry/` — dataset/task definitions (not implemented)
  - `data/` — GEO fetch and prepare (not implemented)
  - `transforms/` — modality-aware preprocessing (not implemented)
  - `models/` — classifier factory (not implemented)
  - `tuning/` — Optuna search (not implemented)
  - `evaluation/` — nested CV and MLflow (not implemented)
  - `cli/` — command-line entrypoints (not implemented)
  - `embeddings/` — transcript embedding experiment stub (not implemented)
- `configs/` — YAML configs for datasets, tasks, transforms, models (empty)
- `scripts/` — thin CLI wrappers (not implemented)
- `tests/` — pytest suite
- `data/datasets/` — raw and processed data (gitignored)
- `docs/PROGRESS.md` — linear work log

## Datasets

| GEO ID | Modality | Status |
|--------|----------|--------|
| GSE94873 | RT-qPCR | planned |
| GSE145281 | Bulk RNA-seq | planned |
| GSE188737 | scRNA-seq | planned |
| GSE78220 | Bulk RNA-seq | planned |
| GSE91061 | Bulk RNA-seq | planned |

## Run

Not yet available. Planned commands:

```bash
uv run python scripts/fetch_dataset.py --geo GSE94873
uv run python scripts/prepare_dataset.py --geo GSE94873
uv run python scripts/run_experiment.py --dataset GSE94873 --task response
```
