---
name: data-quality
description: Define and implement data-quality checks and contracts (dbt tests, pandera / Great Expectations, SQL assertions) for a table, model or pipeline. Use when adding a pipeline or model, after a data incident, or when the user asks for data validation.
argument-hint: <table | dbt model | pipeline step>
---
# Data quality

Target: `$ARGUMENTS`. Delegate to `data-engineer`.

1. **Contract.** Grain and primary key, column types, nullability, allowed values and ranges,
   referential integrity, freshness SLA, expected volume range.
2. **Choose the mechanism the repo already uses**:
   - dbt: `unique`, `not_null`, `relationships`, `accepted_values` in YAML; `dbt_utils` or
     `dbt_expectations` for ranges and row counts; `freshness` on sources; model `contract:
     enforced: true` for marts.
   - Python pipelines: `pandera` schemas (or Great Expectations) validated at step boundaries.
   - Spark: assertions on counts, nulls and keys, writing failures to a quarantine table.
3. **Severity.** `error` blocks downstream; `warn` alerts. Decide per check with the owner.
4. **Tests for the checks.** Use small fixtures that must fail (null key, duplicate, stale data).
5. **Run** scoped (`dbt build --select <model>`, or the pipeline step's tests) and report
   the results.
6. **Observability.** Make sure failures surface (alerts, logs) and note the runbook in repo
   memory with `remember`.
