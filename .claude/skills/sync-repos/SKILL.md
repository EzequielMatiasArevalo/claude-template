---
name: sync-repos
description: Show status of all repo/ submodules and update them to their tracked upstream branch, flagging repos whose memory is now stale. Use when the user asks to sync, update, pull or check status of the cloned repos.
argument-hint: [status|update] [name]
---
# Sync repos

Mode: `$ARGUMENTS` (default `status`).

**status** (read-only):
```bash
git submodule status
git submodule foreach --quiet 'echo "== $name ($(git rev-parse --abbrev-ref HEAD))"; git status -sb | head -5'
```

**update** (fetches network, so confirm first if any submodule has local changes):
```bash
git submodule update --init --recursive --remote --merge -- [repo/<name>]
```
Never use `--force` and never discard local changes. If a merge conflicts, stop and report.

After an update, compare each repo's new HEAD with `head_at_memory` in `memory/repos.json`.
If there are more than ~20 commits, or if manifests, CI, or the top-level structure changed
(`git -C repo/<name> diff --stat <old>..HEAD -- '*.toml' 'package.json' '*.tf' 'dbt_project.yml' Makefile .github`),
recommend `/refresh-repo-memory <name>`.

Report a table: repo | branch | old → new | local changes | memory stale?. The pointer bumps
in the workspace are a separate commit (`chore(repo): bump submodules`), and only if asked.
