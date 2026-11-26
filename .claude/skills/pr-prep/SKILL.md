---
name: pr-prep
description: Prepare a pull/merge request for a repo/ submodule (or the workspace) by checking the branch and verification evidence, reviewing the diff, summarizing risk and rollback, and drafting the PR title and body; push and PR creation only after human approval. Use when preparing or opening a PR/MR.
argument-hint: [repo-name] [base-branch]
---
# PR preparation

Target: `$ARGUMENTS` → `repo/<name>` (or the workspace root for `.claude/`, `memory/`, `docs/`
changes). Base defaults to the repo's default branch from memory.

1. **Branch sanity**
   - HEAD must be a feature branch, not `main`/`master`/`develop`.
   - `git -C repo/<name> fetch origin` (asks permission), then
     `git -C repo/<name> log --oneline origin/<base>..HEAD` and
     `git -C repo/<name> diff --stat origin/<base>...HEAD`.
   - Uncommitted changes? Commit them with the `commit` skill first, or stop and ask.
2. **Verification evidence**: run lint, typecheck and tests from
   `memory/repos/<name>/commands.md`. Record exact commands and pass/fail counts. Never claim
   a check passed if it wasn't run.
3. **Review gate**: run `/parallel-review <name>` (or at least `code-reviewer`, plus
   `security-auditor` when auth, input, secrets, IAM or dependencies changed). No unresolved
   **Blocking** findings.
4. **Draft the PR**:
   - Title in Conventional Commits form (≤ 72 chars).
   - Body sections: **Summary** (what and why, 2–4 bullets), **Changes** (grouped by module),
     **Verification** (commands and results), **Risk and rollback** (migrations, feature flags,
     IaC plan summary, backward compatibility), **Follow-ups**.
   - Use the repo's PR template if it has one (`.github/pull_request_template.md`,
     `.gitlab/merge_request_templates/`).
5. **Human-gated publish**: show the title and body, then ask before
   `git -C repo/<name> push -u origin <branch>` and
   `gh pr create --draft --title ... --body-file ...` (or `glab mr create --draft`).
   Return the PR URL.
