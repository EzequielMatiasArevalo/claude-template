---
name: commit
description: Prepare a clean Conventional Commit inside a repo submodule (or the workspace): verify, review, stage intentionally and write the message. Use when the user asks to commit changes.
argument-hint: [repo-name] [message hint]
---
# Commit

Target: `$ARGUMENTS`. Commits happen **inside the submodule** (`git -C repo/<name> ...`) unless
the change is to the workspace itself (`.claude/`, `memory/`, `docs/`, submodule pointers).

1. **Branch check.** If on the default branch (`main`, `master`, `develop`), create a
   feature branch first: `git -C repo/<name> switch -c <type>/<short-slug>`.
2. **Verify.** Run the repo's lint, typecheck and fast tests (from its memory
   `commands.md`). Don't commit failing code unless the user explicitly says so; if they do,
   note it in the commit body.
3. **Review.** For non-trivial diffs, delegate to `code-reviewer` and fix Blocking findings.
4. **Stage intentionally.** Use `git add <paths>`, never blind `git add -A`. Check for secrets,
   large files, notebooks with outputs, and generated artifacts: `git diff --cached --stat`.
5. **Message.** Use Conventional Commits:
   `<type>(<scope>): <imperative summary ≤ 72 chars>`, where type is one of
   feat, fix, refactor, perf, test, docs, build, ci, chore, data, model or infra. The body says
   *why*, notes breaking changes (`BREAKING CHANGE:`), and gives refs.
6. Commit. **Don't push** unless asked (pushing is gated by permissions).
7. If the submodule moved, tell the user the workspace pointer changed. Bumping it is a
   separate workspace commit: `chore(repo): bump <name>`.
