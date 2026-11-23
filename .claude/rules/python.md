---
paths:
  - "**/*.py"
  - "**/pyproject.toml"
---
# Python rules

- **Environment**: use `uv` (`uv sync`, `uv run <cmd>`, `uv add <pkg>`). Never `pip install` into
  the system interpreter. If the repo uses poetry/conda/pip-tools, follow the repo.
- **Style**: `ruff check` + `ruff format` (line length from `pyproject.toml`). Type hints on all
  public functions; run `mypy` or `pyright` when configured.
- **Structure**: `src/` layout for packages; pure functions for transforms; side effects (I/O,
  network, clocks, randomness) at the edges and injectable for tests.
- **Tests**: `pytest`, tests mirror the source tree, fixtures in `conftest.py`, parametrize over
  copy-paste. Mark slow/integration tests (`@pytest.mark.slow`) so the fast loop stays fast.
- **Errors**: raise specific exceptions; never bare `except:`; log with `logging` (no `print` in
  library code). Don't log secrets or PII.
- **Config**: settings via env vars / pydantic-settings; no hard-coded paths, credentials, or
  account/project IDs.
- **Dependencies**: add with `uv add` (updates lockfile); justify new heavy deps.
