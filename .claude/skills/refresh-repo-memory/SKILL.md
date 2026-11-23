---
name: refresh-repo-memory
description: Re-analyze an existing repo under repo/<name> and update its agent memory, rule and expert agent without losing curated facts. Use after big upstream changes, when memory is missing or stale, or when the session snapshot says a submodule has no memory.
argument-hint: <name> | --all
---
# Refresh repo memory

Target: `$ARGUMENTS` (a repo name, or `--all` for every entry in `memory/repos.json`).
`SK=.claude/skills/clone-repo/scripts`. Run from the workspace root.

For each target `<name>`:

1. Ensure it's checked out: `git submodule update --init -- repo/<name>`.
2. Show what changed since memory was written: read `head_at_memory` from
   `memory/repos.json`, then run `git -C repo/<name> log --oneline <head_at_memory>..HEAD | head -50`
   and `git -C repo/<name> diff --stat <head_at_memory>..HEAD | tail -5`.
3. `mkdir -p .claude/tmp && python3 $SK/detect_stack.py repo/<name> > .claude/tmp/detect-<name>.json`
4. `python3 $SK/scaffold_memory.py --name <name> --detect .claude/tmp/detect-<name>.json --refresh`
   This regenerates only `source: auto` files and keeps `source: curated` ones.
5. Delegate to `repo-cartographer`, with the commit range from step 2 as focus.
6. **Merge**, don't overwrite: update curated facts that are now wrong, add new facts, and
   delete facts proven obsolete. Keep `MEMORY.md` in sync.
7. `rm -f .claude/tmp/detect-<name>.json`, then report what changed in memory (a short diff
   summary) and any open questions.

If the repo directory exists but isn't in `memory/repos.json` (orphan submodule), get its URL
with `git config -f .gitmodules submodule.<name>.url` and run steps 3–6 without `--refresh`.
