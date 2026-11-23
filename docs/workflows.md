# Workflows

How to use the agents and skills in this template for common work. `→` means "then".

## Onboard a repository
`/clone-repo <url> [name] [branch]` → review `memory/repos/<name>/` → commit the workspace.
Later: `/sync-repos update` → `/refresh-repo-memory <name>` when flagged stale.

## Software engineering: feature or bug fix
1. Plan mode (shift+tab): explore with `repo-<name>-expert`, then agree on acceptance criteria.
2. `/tdd <behavior>`, small slices.
3. `code-reviewer` (and `security-auditor` if the change touches auth, input, secrets or deps).
4. `/commit <name>`, then push the branch and open a PR/MR yourself (pushing asks permission).
5. `/remember <name> <learning>` for anything non-obvious.

Bug: `debugger` (reproduce → isolate → fix → regression test) → steps 3–5.

## Machine learning
`/eda <data>` → `/ml-experiment <hypothesis>` (baseline, time-aware splits, tracked run) →
`ml-engineer` productionizes into `src/` with tests → `/data-quality` on features →
`code-reviewer` → `/commit`. Write a model card with `docs-writer`.

## Data science / analytics
`/eda` → `data-scientist` for tests, intervals and causal caveats → a notebook that runs
top-to-bottom, plus a findings summary. Promote reusable code to modules.

## Data engineering (SQL / dbt / Spark)
`data-engineer` designs the change → `/data-quality <model>` → `dbt build --select <model>+`
(asks permission) → `code-reviewer` → `/commit`.

## Infrastructure as Code (Terraform/OpenTofu, AWS/GCP)
`/iac-change <request>` → static checks + `security-auditor` → `plan` (human-approved) →
risk summary → **a human or CI applies**. Claude can't run apply or destroy (blocked by
permissions and hooks).

## Architecture decisions
`architect` for options → `/adr <title>` → the human accepts → `remember` a pointer.

## Guardrails at a glance
| Guard | Where |
|---|---|
| Blocked: apply/destroy, force-push, push to main, secret reads, `curl \| sh`, destructive SQL/cloud deletes | `.claude/hooks/guard_bash.py` + `permissions.deny` |
| Blocked edits: `.env*`, state, keys, lockfiles, `.git/` | `.claude/hooks/protect_files.py` |
| Ask first: push, plan, dbt run/build, cloud CLIs, kubectl, submodule add/remove | `permissions.ask` |
| Auto-format: ruff, terraform fmt, prettier (if local), sqlfluff (if configured) | `.claude/hooks/format_on_edit.py` |

## Customizing per person
Put personal overrides in `.claude/settings.local.json` and `CLAUDE.local.md` (both gitignored).
Team-wide MCP servers go in `.mcp.json` (see `.mcp.json.example`).
