---
paths:
  - "**/*spark*/**/*.py"
  - "**/jobs/**/*.py"
  - "**/pipelines/**/*.py"
---
# Spark / PySpark rules

- Use DataFrame API / Spark SQL, not RDDs or Python UDFs, unless justified (prefer
  `pandas_udf` if a UDF is unavoidable).
- Define explicit schemas for reads (no `inferSchema` in production jobs).
- Avoid `collect()` / `toPandas()` on unbounded data; use `limit`, sampling, or aggregates.
- Partition writes by query-relevant columns; watch for small-files; use `broadcast()` for
  small dimension joins; check skew.
- Jobs are idempotent (overwrite partitions / MERGE), parameterized by run date, and
  testable locally with a small `SparkSession` fixture (`local[2]`).
