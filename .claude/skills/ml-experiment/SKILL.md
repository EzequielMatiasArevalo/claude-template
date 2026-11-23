---
name: ml-experiment
description: Design, run and document a reproducible ML experiment (training, evaluation, comparison to baseline) with tracked params, data version, seed and metrics. Use for model training, hyperparameter search, feature experiments, forecasting backtests, or model comparisons.
argument-hint: <hypothesis or experiment goal>
---
# ML experiment

Goal: `$ARGUMENTS`. Delegate to `ml-engineer` for pipeline code and `data-scientist` for design
and evaluation.

1. **Hypothesis.** "Changing X will improve metric M on segment S by ≥ Δ, because ...". Name
   the decision this informs.
2. **Setup** (from repo memory): data source and **version** (snapshot, partition date, DVC
   hash), split strategy (time-based for temporal data, with rolling-origin backtest folds for
   forecasting), primary metric and guardrail metrics, and the **baseline** (naive/seasonal
   naive/current prod model).
3. **Leakage check.** Features available at prediction time only, no target-derived features,
   and splits respect time and entity boundaries.
4. **Config.** Put params in a config file (not inline). Set seeds for all frameworks. Record
   the git commit of the repo.
5. **Run** on a sample first (smoke test), then the full run. Use the repo's tracker (MLflow,
   W&B, SageMaker or Vertex Experiments) to log params, metrics, artifacts, data version and
   commit.
6. **Evaluate.** Compare to the baseline with confidence intervals or fold variance, break
   down by segment, plot errors and residuals, and do sanity checks (calibration, bias).
7. **Record** a short experiment note in the repo (e.g. `experiments/<date>-<slug>.md`, or
   wherever the repo keeps them): hypothesis, setup, results table, conclusion, next steps.
   Save durable learnings with `remember`.

Never train on production PII without approval, and never overwrite registered models.
