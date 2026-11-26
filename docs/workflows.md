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

## GenAI / LLM / agentic features
`ai-agent-engineer` designs the smallest thing that works (one structured call before tool loops
before multi-agent) → `/llm-eval <component>` builds golden and adversarial sets and a baseline
→ change the prompt, model or retrieval → re-run the eval and ship only if no slice regresses →
`security-auditor` for prompt injection and PII → `/commit`.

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

## Pull requests
`/commit` → `/parallel-review <name>` (reviewers run concurrently and give one merge verdict) →
`/pr-prep <name>` (verification evidence, risk and rollback, PR body) → you approve the push
and `gh pr create --draft`.

## Security & supply-chain audit
`/security-audit <name>` before releases or when onboarding untrusted code: scanners (gitleaks,
pip-audit, npm audit, checkov/trivy) plus `security-auditor` → severity table with quick wins.

## Incidents
`/incident-triage <symptom>`: scope the blast radius → propose a reversible mitigation (a human
runs it) → `debugger` / `devops-sre` / `data-engineer` find the root cause → backfill and
`/data-quality` → blameless postmortem → `remember` the lesson.

## Performance and cost
`performance-profiler` (baseline → profile → fix the dominant bottleneck → before/after numbers).
`finops-cost-reviewer` on Terraform, warehouse, GPU and LLM changes before they ship.

## Architecture decisions
`architect` for options → `/adr <title>` → the human accepts → `remember` a pointer.

## Guardrails at a glance
| Guard | Where |
|---|---|
| Blocked: apply/destroy, state mutation, force-push, push to main, secret reads, `sudo`, `curl \| sh`, destructive SQL | `.claude/hooks/guard_bash.py` (deny tier) + `permissions.deny` |
| Always confirm (even if allowed): kubectl/helm mutations, cloud deletes, dbt `--full-refresh`, non-dry-run `bq`, hard reset in `repo/` | `.claude/hooks/guard_bash.py` (ask tier) |
| Blocked reads and edits: `.env*`, `*.tfstate*`, keys, cloud credentials. Blocked edits: lockfiles, `.git/` | `.claude/hooks/protect_files.py` |
| Ask first: push, plan, dbt run/build, cloud CLIs, kubectl, submodule add/remove | `permissions.ask` |
| Self-test of all of the above | `python3 scripts/validate_workspace.py` |
| Auto-format: ruff, terraform fmt, prettier (if local), sqlfluff (if configured) | `.claude/hooks/format_on_edit.py` |

## Customizing per person
Put personal overrides in `.claude/settings.local.json` and `CLAUDE.local.md` (both gitignored).
Team-wide MCP servers go in `.mcp.json` (see `.mcp.json.example`).
