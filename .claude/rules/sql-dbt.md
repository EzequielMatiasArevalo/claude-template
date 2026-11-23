---
paths:
  - "**/*.sql"
  - "**/dbt_project.yml"
  - "**/models/**/*.yml"
  - "**/models/**/*.yaml"
---
# SQL / dbt rules

- **dbt layering**: `staging` (1:1 with sources, rename/cast only) → `intermediate` →
  `marts` (business entities). Sources declared in `sources.yml` with freshness.
- **Every model**: documented in YAML; primary key has `unique` + `not_null` tests;
  relationships tested on foreign keys. Use `dbt_utils`/`dbt_expectations` where available.
- **Style**: lowercase keywords or follow `.sqlfluff`; CTEs over subqueries; explicit column
  lists (no `SELECT *` outside staging import CTEs); qualify columns in joins.
- **Run scope**: `dbt build --select <model>+` or `state:modified+`; never full-refresh
  production incrementals without human approval.
- **Incrementals**: define `unique_key` and `on_schema_change`; handle late-arriving data.
- **Warehouse cost**: filter on partition/cluster columns (BigQuery `_PARTITIONTIME`,
  Snowflake clustering, Athena partitions); estimate bytes scanned before running ad-hoc
  queries on large tables (`bq query --dry_run`).
- No DDL/DML that drops or truncates data from Claude: write a migration for human review.
