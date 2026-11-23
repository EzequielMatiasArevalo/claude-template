---
paths:
  - "**/*.ipynb"
  - "**/notebooks/**"
---
# Notebook rules (Data Science / ML)

- Notebooks are for **exploration and communication**, not production logic. Anything reused
  twice moves into a tested module under `src/` and is imported back.
- Top cell: purpose, data sources (with version/date), and environment (`uv run jupyter ...`).
- Must run top-to-bottom on a fresh kernel. Set seeds explicitly.
- Clear large outputs before committing; never commit data samples containing PII or secrets.
- Prefer `nbstripout` / `jupytext` pairing (`.py:percent`) when the repo uses it, so diffs are
  reviewable.
- Every chart has a title, labelled axes with units, and a one-line takeaway in markdown.
