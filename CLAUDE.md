# Workspace guide for Claude

This is a **meta-workspace**: a Claude Code harness (agents, skills, hooks, rules,
memory) that wraps one or more product repositories mounted as **git submodules
under `repo/`**. It serves Software Engineering, Machine Learning, Data Science and
Infrastructure-as-Code (IaC) work.

## Layout

| Path | Purpose |
|---|---|
| `repo/<name>/` | Cloned repositories (git submodules). Treat each as its own project with its own conventions. |
| `memory/repos/<name>/` | Durable agent memory for one repo. `MEMORY.md` is the index. |
| `memory/MEMORY.md` | Workspace-wide memory (cross-repo facts, team preferences). |
| `memory/repos.json` | Registry of cloned repos (name, url, branch, stack, dates). |
| `.claude/rules/` | Modular rules. Language rules load by file glob; `repo-<name>.md` loads when touching `repo/<name>/**`. |
| `.claude/agents/` | Subagents (reviewers, specialists, per-repo experts `repo-<name>-expert`). |
| `.claude/skills/` | Workflows: `clone-repo`, `refresh-repo-memory`, `remove-repo`, `sync-repos`, `remember`, `tdd`, `commit`, `pr-prep`, `parallel-review`, `iac-change`, `ml-experiment`, `llm-eval`, `eda`, `data-quality`, `security-audit`, `incident-triage`, `adr`, `validate-workspace`. |
| `.claude/hooks/` | Guardrails (deny / ask tiers for commands, read+write protection for secrets and state) and auto-formatting. |
| `docs/` | Workflows (`workflows.md`), Claude Code tips (`recommendations.md`) and ADRs (`docs/adr/`). |

## Working on a repo under `repo/`

1. **Read its memory first**: `memory/repos/<name>/MEMORY.md` (the matching
   `.claude/rules/repo-<name>.md` is auto-loaded when you touch its files and
   summarizes it).
2. Run commands **from inside the repo directory** (`cd repo/<name> && ...`) and use
   *that repo's* toolchain (its `pyproject.toml`, `package.json`, `Makefile`, etc.).
3. The repo's own `CLAUDE.md` / `AGENTS.md` / `CONTRIBUTING.md`, if present, win over
   generic rules in this workspace.
4. Commits go **inside the submodule** on a feature branch. Never commit on the
   submodule's default branch, never force-push. Bumping the submodule pointer in this
   workspace is a separate, explicit commit.
5. When you learn something non-obvious and durable about a repo, save it with the
   `remember` skill (into `memory/repos/<name>/`). Don't store what the code or git
   history already says.

New repo? Use **`/clone-repo <git-url> [name] [branch]`**. It adds the submodule,
analyzes it, and generates its memory, path-scoped rule and expert agent.

## Engineering principles (all domains)

- **Plan, then change.** For non-trivial work: explore → plan with acceptance criteria →
  implement in small slices → verify → review. Use plan mode for multi-file changes.
- **Tests are the contract.** Write or update tests with every behavior change; run the
  narrowest relevant test first, then the suite. Never weaken a test to make it pass.
- **Verify before claiming done.** Run lint, type checks and tests and report actual
  output. If something wasn't run, say so.
- **Small, reviewable diffs.** One concern per commit; Conventional Commits messages.
- **No secrets in code, logs, memory or prompts.** Use env vars and secret managers.
  `.env*`, `*.tfstate`, credentials and keys are blocked by hooks; don't work around it.
- **Reproducibility.** Pin dependencies (lockfiles), seed randomness, version data and
  models, and record how results were produced.
- **Least privilege, reversible actions.** Prefer dry-runs (`terraform plan`, `--dry-run`).
  Anything that applies infrastructure, deletes data, or pushes to shared branches needs
  explicit human confirmation.

## Domain playbooks (details live in `.claude/rules/` and skills)

- **Python / ML / DS**: `uv` envs, `ruff` lint+format, `mypy`/`pyright`, `pytest`. Keep
  notebooks for exploration; promote logic into tested modules. Track experiments
  (params, data version, metrics, seed). Skills: `ml-experiment`, `eda`, `data-quality`.
- **GenAI / LLM / agents**: typed structured outputs, versioned prompts, offline eval gate before
  any prompt/model/retrieval change, untrusted-input and PII defenses. Skill: `llm-eval`.
- **Containers & CI/CD**: pinned multi-stage images, non-root, no secrets in layers, minimal CI
  permissions, OIDC instead of long-lived keys.
- **IaC (Terraform/OpenTofu, AWS/GCP)**: `fmt` → `validate` → `tflint` → security scan
  → `plan`. **Never `apply`/`destroy` from Claude.** Skill: `iac-change`.
- **TypeScript / Node**: use the repo's package manager (lockfile decides), strict TS,
  eslint/prettier, vitest/jest.
- **SQL / dbt / Spark**: `dbt build --select state:modified+` or scoped selectors,
  sqlfluff, key tests (unique/not_null), no `SELECT *` in models, partition-aware Spark.

## Subagents: when to delegate

| Agent | Use for |
|---|---|
| `repo-cartographer` | Read-only deep analysis of a repo (used by `clone-repo`). |
| `repo-<name>-expert` | Questions or tasks scoped to one cloned repo. |
| `architect` | Design options, ADRs, service boundaries. |
| `code-reviewer` | Independent review of a diff before commit/PR. |
| `security-auditor` | Secrets, injection, IAM, dependency and supply-chain risk. |
| `test-engineer` | Test strategy and writing missing tests. |
| `debugger` | Reproduce → isolate → fix failing behavior. |
| `iac-engineer` | Terraform/OpenTofu on AWS/GCP; plan review. |
| `ml-engineer` | Training/serving pipelines, MLOps, reproducibility. |
| `data-scientist` | EDA, statistics, experiment design, model evaluation. |
| `data-engineer` | SQL, dbt, Spark, pipelines, data quality. |
| `ai-agent-engineer` | LLM apps, RAG, tool-using agents, MCP servers, eval harnesses. |
| `devops-sre` | Dockerfiles, CI/CD, Kubernetes/Helm, observability, SLOs. |
| `performance-profiler` | Profiling code, SQL/warehouse plans, Spark skew, slow tests. |
| `finops-cost-reviewer` | Read-only cost review: cloud, warehouse, GPU, LLM tokens. |
| `docs-writer` | READMEs, runbooks, API docs. |

Delegate broad searches and independent reviews; keep tightly-coupled edits in the main
thread. Reviews should come from an agent that did not write the code. For a full pre-PR
review, `/parallel-review` launches the relevant reviewers concurrently.

## Commands quick reference

```bash
scripts/bootstrap.sh                      # first-time setup (submodules, pre-commit, validation)
python3 scripts/validate_workspace.py     # check agents/skills/rules/hooks/memory after edits
git submodule update --init --recursive   # fetch all cloned repos
git submodule foreach 'git status -sb'    # status across repos
pre-commit run --all-files                # workspace checks
```
