---
name: remove-repo
description: Remove a repository submodule from repo/<name> and optionally archive or delete its agent memory, rule and expert agent. Use when the user wants to remove, drop, or detach a cloned repo.
argument-hint: <name> [--keep-memory]
disable-model-invocation: true
---
# Remove repo

Target: `$ARGUMENTS`. This is destructive, so confirm with the user first and show:
- `git -C repo/<name> status --short` and `git -C repo/<name> log --branches --not --remotes --oneline`
  (uncommitted or unpushed work would be lost).

If they confirm:

```bash
git submodule deinit -f -- repo/<name>
git rm -f repo/<name>
rm -rf .git/modules/<name>
```
(If `.git` is a file because the workspace itself is a worktree or submodule, resolve the
modules dir with `git rev-parse --git-common-dir`.)

Memory:
- Default: move `memory/repos/<name>/` to `memory/archive/<name>-<YYYY-MM-DD>/` so the
  knowledge survives if the repo comes back.
- With `--keep-memory`: leave it in place.
- Always delete `.claude/rules/repo-<name>.md` and `.claude/agents/repo-<name>-expert.md`,
  and remove the entry from `memory/repos.json`.

Finish with `git status --short` and a suggested commit message
`chore(repo): remove <name> submodule`. Don't commit unless asked.
