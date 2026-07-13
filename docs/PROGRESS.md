# Progress log

Linear record of completed work. Newest entry at the bottom.

## 2026-07-14 — uv project scaffold + repo layout (todo: uv-init, Phase 1 & 3)

- Initialized uv project with Python 3.12
- Added `pyproject.toml` with ML dependencies, ruff, and pytest config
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
