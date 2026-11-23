---
name: eda
description: Structured exploratory data analysis of a dataset or table that profiles quality, distributions, relationships, temporal patterns and leakage risks, and ends with actionable findings. Use when the user wants to explore, understand or profile data.
argument-hint: <dataset path | table | query>
---
# Exploratory data analysis

Data: `$ARGUMENTS`. Delegate to `data-scientist` for depth.

1. **Question first.** What decision or model is this for? Define the grain (what one row is).
2. **Load safely.** Use a sample or aggregated query for large tables (dry-run cost check on
   BigQuery or Athena). Prefer polars or duckdb for local files. Never print PII. Mask or
   aggregate.
3. **Profile:** row count, columns and types, missingness per column, duplicates on the
   expected key, cardinality, numeric ranges and outliers, invalid categories.
4. **Distributions:** histograms or quantiles for numerics, top-k for categoricals, and the
   target distribution and balance.
5. **Time:** coverage and gaps, seasonality (weekly or yearly), trend, structural breaks, and
   late-arriving data. Essential for forecasting and demand sensing.
6. **Relationships:** correlations with the target, interactions, segment differences, and
   leakage suspects (features too predictive, or computed after the event).
7. **Output:** a notebook or script that runs top-to-bottom, plus a summary of 5–10 findings,
   each with evidence (chart or table), implication, and next action (cleaning rule, feature
   idea, data-quality check, question for the owner).
