#!/usr/bin/env python3
"""Detect a repository's stack, tooling and likely commands. Read-only, no network.

Usage: detect_stack.py <repo-path>   -> prints JSON to stdout
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tomllib
from collections import Counter
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".terraform", "dist",
             "build", ".mypy_cache", ".ruff_cache", ".pytest_cache", "target", ".next",
             "site-packages", ".tox", "dbt_packages", "logs", ".idea", ".vscode"}
EXT_LANG = {".py": "python", ".ipynb": "jupyter", ".ts": "typescript", ".tsx": "typescript",
            ".js": "javascript", ".jsx": "javascript", ".mjs": "javascript", ".tf": "terraform",
            ".hcl": "hcl", ".sql": "sql", ".go": "go", ".rs": "rust", ".java": "java",
            ".scala": "scala", ".kt": "kotlin", ".r": "r", ".R": "r", ".sh": "shell",
            ".yaml": "yaml", ".yml": "yaml", ".cs": "csharp", ".rb": "ruby"}
MAX_FILES = 50_000


def walk(root: Path):
    count = 0
    stack = [root]
    while stack:
        d = stack.pop()
        try:
            entries = list(d.iterdir())
        except OSError:
            continue
        for e in entries:
            if e.is_dir() and not e.is_symlink():
                if e.name not in SKIP_DIRS:
                    stack.append(e)
            elif e.is_file():
                count += 1
                if count > MAX_FILES:
                    return
                yield e


def read(p: Path, limit: int = 200_000) -> str:
    try:
        return p.read_text(errors="replace")[:limit]
    except OSError:
        return ""


def git(root: Path, *args: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                              timeout=15).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 64
    root = Path(sys.argv[1]).resolve()
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 66

    langs: Counter[str] = Counter()
    files = []
    for f in walk(root):
        rel = f.relative_to(root)
        files.append(rel)
        lang = EXT_LANG.get(f.suffix)
        if lang:
            langs[lang] += 1
    names = {p.name for p in files}
    relset = {str(p) for p in files}

    def has(*globs: str) -> list[str]:
        out = []
        for g in globs:
            out += [str(p) for p in files if p.match(g)]
        return sorted(set(out))[:20]

    stack: set[str] = set()
    tools: dict[str, list[str]] = {}
    commands: dict[str, str] = {}

    # ---- Python
    pyproject = root / "pyproject.toml"
    py_deps: list[str] = []
    if pyproject.exists():
        stack.add("python")
        try:
            data = tomllib.loads(read(pyproject))
        except tomllib.TOMLDecodeError:
            data = {}
        proj = data.get("project", {})
        py_deps = [re.split(r"[ <>=!~\[;]", d, maxsplit=1)[0].lower()
                   for d in proj.get("dependencies", [])]
        for grp in (proj.get("optional-dependencies", {}) or {}).values():
            py_deps += [re.split(r"[ <>=!~\[;]", d, maxsplit=1)[0].lower() for d in grp]
        for grp in (data.get("dependency-groups", {}) or {}).values():
            py_deps += [re.split(r"[ <>=!~\[;]", d, maxsplit=1)[0].lower()
                        for d in grp if isinstance(d, str)]
        poetry = data.get("tool", {}).get("poetry", {})
        py_deps += [k.lower() for k in (poetry.get("dependencies") or {})]
        tool_cfg = data.get("tool", {})
        tools["python"] = [k for k in ("ruff", "black", "isort", "mypy", "pyright", "pytest",
                                       "poetry", "hatch", "pdm", "uv", "coverage") if k in tool_cfg]
    for req in [p for p in files if re.match(r"requirements.*\.txt$", p.name)][:5]:
        stack.add("python")
        py_deps += [re.split(r"[ <>=!~\[;]", l.strip(), maxsplit=1)[0].lower()
                    for l in read(root / req).splitlines() if l.strip() and not l.startswith(("#", "-"))]
    if "environment.yml" in names or "environment.yaml" in names:
        stack.add("python"); tools.setdefault("python", []).append("conda")
    if langs["python"] and "python" not in stack:
        stack.add("python")
    py_deps = sorted(set(py_deps))
    if "python" in stack:
        pm = ("uv" if "uv.lock" in names else "poetry" if "poetry.lock" in names
              else "pdm" if "pdm.lock" in names else "conda" if "environment.yml" in names
              else "pip")
        tools.setdefault("python", []).insert(0, f"pm:{pm}")
        run = {"uv": "uv run ", "poetry": "poetry run ", "pdm": "pdm run "}.get(pm, "")
        commands["py_setup"] = {"uv": "uv sync", "poetry": "poetry install", "pdm": "pdm install",
                                "conda": "conda env create -f environment.yml"}.get(
            pm, "python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt")
        if "pytest" in py_deps or "pytest" in tools.get("python", []) or has("tests/**/*.py", "test_*.py"):
            commands["py_test"] = f"{run}pytest"
        if "ruff" in py_deps or "ruff" in tools.get("python", []) or "ruff.toml" in names:
            commands["py_lint"] = f"{run}ruff check . && {run}ruff format --check ."
        if "mypy" in py_deps or "mypy" in tools.get("python", []):
            commands["py_typecheck"] = f"{run}mypy ."

    ml_markers = {"torch", "tensorflow", "keras", "scikit-learn", "sklearn", "xgboost",
                  "lightgbm", "catboost", "transformers", "statsmodels", "prophet", "sktime",
                  "darts", "neuralforecast", "statsforecast", "mlflow", "wandb", "optuna",
                  "sagemaker", "google-cloud-aiplatform", "dvc", "pytorch-lightning", "jax"}
    ds_markers = {"pandas", "polars", "numpy", "scipy", "matplotlib", "seaborn", "plotly",
                  "jupyter", "notebook", "jupyterlab", "duckdb", "pyarrow"}
    data_markers = {"pyspark", "dbt-core", "apache-airflow", "dagster", "prefect",
                    "great-expectations", "pandera", "sqlalchemy", "google-cloud-bigquery",
                    "boto3", "databricks-sdk", "delta-spark", "snowflake-connector-python"}
    genai_markers = {"anthropic", "claude-agent-sdk", "openai", "google-genai", "vertexai",
                     "langchain", "langchain-core", "langgraph", "llama-index", "pydantic-ai",
                     "dspy", "dspy-ai", "vllm", "litellm", "mcp", "fastmcp", "ragas", "deepeval",
                     "instructor", "chromadb", "qdrant-client", "pgvector", "sentence-transformers"}
    ml = sorted(set(py_deps) & ml_markers)
    ds = sorted(set(py_deps) & ds_markers)
    de = sorted(set(py_deps) & data_markers)
    genai = sorted(set(py_deps) & genai_markers)
    if genai: stack.add("genai")
    if ml: stack.add("ml")
    if ds or langs["jupyter"]: stack.add("data-science")
    if de: stack.add("data-engineering")

    # ---- Node / TS
    pkg = root / "package.json"
    if pkg.exists():
        stack.add("typescript" if langs["typescript"] or "tsconfig.json" in names else "javascript")
        try:
            pj = json.loads(read(pkg))
        except json.JSONDecodeError:
            pj = {}
        pm = ("pnpm" if "pnpm-lock.yaml" in names else "yarn" if "yarn.lock" in names
              else "bun" if "bun.lockb" in names or "bun.lock" in names else "npm")
        tools["node"] = [f"pm:{pm}"]
        commands["node_setup"] = f"{pm} install"
        for s in ("lint", "typecheck", "test", "build", "dev", "start", "format"):
            if s in (pj.get("scripts") or {}):
                commands[f"node_{s}"] = f"{pm} run {s}"
        deps = {**(pj.get("dependencies") or {}), **(pj.get("devDependencies") or {})}
        tools["node"] += sorted(k for k in deps if k in {
            "typescript", "eslint", "prettier", "vitest", "jest", "next", "react", "vue",
            "express", "fastify", "nestjs", "@nestjs/core", "aws-cdk-lib", "cdktf", "zod",
            "playwright", "@playwright/test", "biome", "@biomejs/biome"})
        node_genai = sorted(k for k in deps if k in {
            "@anthropic-ai/sdk", "@anthropic-ai/claude-agent-sdk", "openai", "@google/genai",
            "ai", "@modelcontextprotocol/sdk", "langchain", "@langchain/core", "llamaindex"})
        if node_genai:
            stack.add("genai")
            genai = sorted(set(genai) | set(node_genai))
        if pj.get("workspaces") or "pnpm-workspace.yaml" in names or "turbo.json" in names or "nx.json" in names:
            stack.add("monorepo")

    # ---- Go / Rust
    if "go.mod" in names:
        stack.add("go")
        commands["go_test"] = "go test ./..."
        commands["go_lint"] = "go vet ./..."
    if "Cargo.toml" in names:
        stack.add("rust")
        commands["rust_test"] = "cargo test"
        commands["rust_lint"] = "cargo clippy -- -D warnings"

    # ---- Terraform / IaC
    tf_files = [p for p in files if p.suffix == ".tf"]
    if tf_files:
        stack.add("terraform")
        providers = set()
        for p in tf_files[:400]:
            txt = read(root / p, 50_000)
            providers |= set(re.findall(r'source\s*=\s*"(?:registry\.terraform\.io/)?hashicorp/(\w+)"', txt))
            providers |= set(re.findall(r'^\s*provider\s+"(\w+)"', txt, flags=re.M))
        tools["terraform"] = sorted(providers)
        if "aws" in providers: stack.add("aws")
        if {"google", "google-beta"} & providers: stack.add("gcp")
        if "azurerm" in providers: stack.add("azure")
        tf_dirs = sorted({str(p.parent) for p in tf_files})
        tools["terraform_dirs"] = tf_dirs[:30]
        commands["tf_check"] = ("terraform fmt -check -recursive && "
                                "terraform -chdir=<dir> init -backend=false && "
                                "terraform -chdir=<dir> validate && tflint --chdir=<dir>")
    if "terragrunt.hcl" in names: stack.add("terragrunt")
    if has("**/Chart.yaml"): stack.add("helm")
    if has("**/kustomization.yaml"): stack.add("kubernetes")
    if "cdk.json" in names: stack.add("aws-cdk")
    if "serverless.yml" in names: stack.add("serverless")

    # ---- dbt / SQL / Spark
    dbt = has("**/dbt_project.yml", "dbt_project.yml")
    if dbt:
        stack.add("dbt")
        tools["dbt_projects"] = dbt
        commands["dbt_build"] = "dbt build --select <model>+"
        prof = read(root / "profiles.yml") if "profiles.yml" in relset else ""
        for wh in ("bigquery", "snowflake", "redshift", "postgres", "databricks", "duckdb",
                   "spark", "athena"):
            if f"type: {wh}" in prof or f"dbt-{wh}" in py_deps:
                tools.setdefault("warehouse", []).append(wh)
    if langs["sql"]: stack.add("sql")
    if "pyspark" in py_deps or "delta-spark" in py_deps: stack.add("spark")
    if ".sqlfluff" in names: tools.setdefault("sql", []).append("sqlfluff")
    if "databricks.yml" in names: stack.add("databricks")

    # ---- Orchestration / ML platform
    if has("**/dags/*.py"): stack.add("airflow")
    if "dvc.yaml" in names or ".dvc" in {p.parts[0] for p in files if p.parts}: stack.add("dvc")
    if "MLproject" in names or "mlflow" in py_deps: stack.add("mlflow")

    # ---- Containers / CI / quality
    ci = has(".github/workflows/*.yml", ".github/workflows/*.yaml", ".gitlab-ci.yml",
             "azure-pipelines.yml", "Jenkinsfile", ".circleci/config.yml",
             "bitbucket-pipelines.yml", "cloudbuild.yaml", "buildspec.yml")
    containers = has("Dockerfile", "**/Dockerfile", "**/Dockerfile.*", "docker-compose*.yml",
                     "compose*.yml", "compose*.yaml")
    task_runners = [n for n in ("Makefile", "justfile", "Taskfile.yml", "noxfile.py", "tox.ini")
                    if n in names]
    if "Makefile" in relset:
        targets = re.findall(r"^([a-zA-Z][\w.-]*)\s*:(?!=)", read(root / "Makefile"), flags=re.M)
        tools["make_targets"] = sorted(set(targets))[:40]
    docs = [d for d in ("README.md", "README.rst", "CONTRIBUTING.md", "CLAUDE.md", "AGENTS.md",
                        "ARCHITECTURE.md", "CODEOWNERS", ".github/CODEOWNERS", "docs")
            if (root / d).exists()]

    top_dirs = sorted({p.parts[0] for p in files if len(p.parts) > 1})[:40]
    result = {
        "path": str(root),
        "default_branch": git(root, "rev-parse", "--abbrev-ref", "HEAD"),
        "head": git(root, "rev-parse", "--short", "HEAD"),
        "remote": git(root, "config", "--get", "remote.origin.url"),
        "last_commit_date": git(root, "log", "-1", "--format=%cs"),
        "commit_count": git(root, "rev-list", "--count", "HEAD"),
        "recent_commits": git(root, "log", "--oneline", "-15").splitlines(),
        "file_count": len(files),
        "languages": dict(langs.most_common(10)),
        "stack": sorted(stack),
        "ml_libs": ml, "genai_libs": genai, "ds_libs": ds, "data_libs": de,
        "tools": tools,
        "commands": commands,
        "ci": ci, "containers": containers, "task_runners": task_runners,
        "docs": docs, "top_level_dirs": top_dirs,
        "pre_commit": ".pre-commit-config.yaml" in names,
        "has_submodules": (root / ".gitmodules").exists(),
        "env_example": has(".env.example", "**/.env.example", ".env.sample", ".env.template"),
    }
    # Strip credentials from remote URL if any slipped through.
    result["remote"] = re.sub(r"//[^/@]+@", "//", result["remote"])
    json.dump(result, sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
