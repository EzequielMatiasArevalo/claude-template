# claude-template

A reusable **Claude Code workspace** for Software Engineering, Machine Learning, Data
Science and Infrastructure-as-Code. Product repositories are mounted as **git submodules
under `repo/`**, and each one gets its own **agent memory** generated automatically.

## Quick start

```bash
git clone <this-template> my-workspace && cd my-workspace
scripts/bootstrap.sh          # submodules, tool check, pre-commit
claude                        # start Claude Code here
```

Inside Claude:

```
/clone-repo git@github.com:org/forecasting.git            # add a repo + generate memory
/clone-repo https://github.com/org/infra.git infra main    # custom name and branch
/sync-repos status                                         # status of all repos
/refresh-repo-memory forecasting                           # update memory after upstream changes
```

## What `/clone-repo` does

```mermaid
flowchart LR
  A[git url] --> B[clone_repo.sh<br/>git submodule add → repo/name]
  B --> C[detect_stack.py<br/>languages, tools, commands, CI, IaC, ML/GenAI libs]
  C --> D[scaffold_memory.py]
  D --> E[memory/repos/name/*.md]
  D --> F[.claude/rules/repo-name.md<br/>paths: repo/name/**]
  D --> G[.claude/agents/repo-name-expert.md]
  D --> H[memory/repos.json]
  C --> I[repo-cartographer subagent<br/>deep read-only analysis]
  I --> E
```

- **Memory** (`memory/repos/<name>/`): overview, commands, architecture, conventions,
  gotchas, domain. One fact per file, indexed by `MEMORY.md`.
- **Path-scoped rule**: auto-loads a short repo summary whenever Claude touches
  `repo/<name>/**`.
- **Expert subagent** `repo-<name>-expert`: reads the full memory before working on that repo.
- **Refresh-safe**: generated files are `source: auto`; once edited they become
  `source: curated` and refreshes keep them.
- Submodules stay untouched. No Claude files are written inside them.

## Contents

| Area | Items |
|---|---|
| **Agents** (`.claude/agents/`) | repo-cartographer, architect, code-reviewer, security-auditor, test-engineer, debugger, iac-engineer, ml-engineer, data-scientist, data-engineer, ai-agent-engineer, devops-sre, performance-profiler, finops-cost-reviewer, docs-writer, plus generated `repo-<name>-expert` |
| **Skills** (`.claude/skills/`) | Repos: clone-repo, refresh-repo-memory, remove-repo, sync-repos, remember. Delivery: tdd, commit, pr-prep, parallel-review. Domains: iac-change, ml-experiment, llm-eval, eda, data-quality. Ops: security-audit, incident-triage, adr, validate-workspace |
| **Rules** (`.claude/rules/`) | python, notebooks, typescript, terraform, sql-dbt, spark, genai-llm, containers-ci, memory (path-scoped), plus generated `repo-<name>` |
| **Hooks** (`.claude/hooks/`) | `guard_bash.py` (deny tier: apply/destroy, force-push, secrets, sudo; ask tier: kubectl/helm, cloud deletes, dbt full-refresh, submodule hard resets), `protect_files.py` (blocks reading and writing secrets/state; writing lockfiles and `.git`), `format_on_edit.py` (ruff/terraform fmt/prettier/sqlfluff), `session_start.py` (workspace snapshot) |
| **Settings** | `.claude/settings.json`: allow / ask / deny permissions tuned for uv, terraform, node, go, rust, dbt, AWS/GCP CLIs |
| **Validation** | `scripts/validate_workspace.py`: frontmatter, hook wiring, 30 hook smoke tests, script syntax, memory registry vs submodules |
| **Docs** | `docs/workflows.md` (per-domain workflows), `docs/recommendations.md` (Claude Code tips), `docs/adr/` (decision records) |

## Requirements

`git`, `python3 >= 3.11` (hooks and scripts use the stdlib only). Optional, and used when
present: `uv`, `ruff`, `terraform`/`tofu`, `tflint`, `checkov`/`trivy`, `node` + package
manager, `dbt`, `sqlfluff`, `pre-commit`.

## Conventions

- Work in repos on feature branches; Conventional Commits; pushing and PRs are human-approved.
- IaC: Claude may `fmt`/`validate`/lint/scan, and `plan` with approval. **Never apply.**
- Personal overrides: `.claude/settings.local.json`, `CLAUDE.local.md` (gitignored).
- See `CLAUDE.md` for the instructions Claude follows, and `docs/workflows.md` for the
  playbooks.

## License

GPL-3.0. See [LICENSE](LICENSE).
