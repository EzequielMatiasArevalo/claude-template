---
name: parallel-review
description: Run a concurrent multi-specialist review of a change (code-reviewer, security-auditor, test-engineer, plus iac-engineer, data-engineer, ai-agent-engineer or finops-cost-reviewer when relevant) and merge the findings into one prioritized merge verdict. Use before committing large changes or opening a PR.
argument-hint: [repo-name] [base-ref]
---
# Parallel multi-agent review

Target: `$ARGUMENTS` → `repo_path` (`repo/<name>`, or `.` for the workspace) and `base_ref`
(default: merge-base with the default branch; use `HEAD` for uncommitted changes).

1. **Scope**
   - `git -C <repo_path> diff --stat <base_ref>` and `git -C <repo_path> diff --name-only <base_ref>`.
   - Nothing changed → say so and stop.
2. **Pick reviewers.** Always: `code-reviewer`, `security-auditor`, `test-engineer`. Add by
   changed files:
   | Changed files | Extra reviewer |
   |---|---|
   | `*.tf`, `*.tfvars`, `*.hcl` | `iac-engineer` (plan-review mode) |
   | `*.sql`, dbt models, Spark jobs, DAGs | `data-engineer` |
   | prompts, agents, RAG, LLM calls | `ai-agent-engineer` |
   | Terraform, warehouse queries, GPU/LLM configs | `finops-cost-reviewer` |
   | Dockerfile, CI workflows, k8s/helm | `devops-sre` |
3. **Fan out in ONE message**: launch every chosen reviewer with the Agent tool in the same
   response so they run concurrently. Give each the same brief: the repo path, base ref, the
   instruction to read `memory/repos/<name>/MEMORY.md`, its focus area, and the required output
   format (`Blocking / Should fix / Nit`, each with `file:line`, failure scenario and fix).
   Reviewers are read-only; none may edit files.
4. **Synthesize** one **Merge readiness report**:
   - Dedupe overlapping findings (keep the most specific); drop findings you can refute by
     reading the code, and say which ones you dropped.
   - Group as **Blocking**, **Should fix**, **Nit / follow-up**, keeping `file:line` and the fix.
   - Verdict: `READY`, `READY WITH FOLLOW-UPS` or `CHANGES REQUIRED`.
5. Don't fix anything unless the user asks. Then fix Blocking items first and re-run only the
   reviewers whose findings changed.
