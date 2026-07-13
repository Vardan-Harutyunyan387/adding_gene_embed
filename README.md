# omics-clf

Leak-free multi-dataset omics classification with Optuna hyperparameter tuning and MLflow experiment tracking.

See [docs/REPO_SUMMARY.md](docs/REPO_SUMMARY.md) for current status and layout.  
See [docs/PROGRESS.md](docs/PROGRESS.md) for the linear work log.

## Quick start

```bash
uv venv .venv
source .venv/bin/activate
uv pip install -e ".[dev]"
uv run pytest
uv run ruff check src tests
```
