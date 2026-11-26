# Getting the most out of Claude Code in this workspace

Practical tips for using this template day to day. Commands like `/plan` are Claude Code
built-ins. Check `/help` on your version, since names occasionally change.

## 1. Pick the lightest way to scale the work

| Mechanism | Use when | Isolation | Cost |
|---|---|---|---|
| **Main thread** | Tightly coupled edits in a few files, quick TDD loops, Q&A | Current checkout | Lowest |
| **One subagent** (`repo-<name>-expert`, `debugger`, `code-reviewer`, ...) | A bounded task whose exploration would clutter your context | Shares the checkout (read-only agents are safest) | Low–medium |
| **Parallel subagents** (`/parallel-review`, `/refresh-repo-memory --all`) | Independent reviews or analyses that can run at the same time | Read-only fan-out | Medium |
| **Parallel sessions in git worktrees** (`git worktree add ../ws-feat -b feat/x`, one `claude` per worktree) | Several *authors* changing code at once | One worktree per session | High; reserve for large work |

Reviews should come from an agent that didn't write the code.

## 2. Built-ins worth using daily

- **Plan mode** (shift+tab): explore and agree on a plan before multi-file or cross-repo changes.
- **`/code-review`** and **`/security-review`**: built-in reviews of the current diff, which
  complement `/parallel-review`.
- **`/compact`**: summarize a long session so context stays sharp; `/clear` between unrelated tasks.
- **`/agents`**: list or create subagents (pick up new `repo-<name>-expert` agents without a restart).
- **`/schedule`** / **`/loop`**: recurring work (see section 5).
- **`/permissions`**, **`/hooks`**: inspect the effective allow/ask/deny rules and hooks.
- **`/memory`**: edit CLAUDE.md files. Repo knowledge belongs in `memory/repos/<name>/` via `remember`.

## 3. Permissions and safety posture

- Start sessions **from the workspace root** (`cd my-workspace && claude`) so `$CLAUDE_PROJECT_DIR`,
  hooks, rules and skills resolve correctly. Hooks fall back to the git root if not.
- Keep the template's `deny` rules and hooks. Add personal allowances in
  `.claude/settings.local.json` (gitignored), not in the shared `settings.json`.
- Prefer prefix-matchable commands (`uv run pytest ...`, `git -C repo/x status`,
  `terraform -chdir=... validate`). Wrapping commands in `bash -c`, `eval` or `$(...)`
  defeats allow rules and causes extra prompts.
- Use the sandbox (`/sandbox`) when running untrusted repos' scripts or tests.
- Run `python3 scripts/validate_workspace.py` after changing hooks, settings, agents or skills.

## 4. Context budget hygiene

- `CLAUDE.md` and rules without `paths:` load into **every** session. Keep them short.
- Generated `.claude/rules/repo-<name>.md` files should stay under ~40 lines. Put depth in
  `memory/repos/<name>/*.md`, which agents read on demand.
- Each enabled MCP server adds tool definitions to the prompt. Put team-wide servers in
  `.mcp.json` only when most repos need them; otherwise enable per user (`claude mcp add --scope local`).

## 5. Scheduled maintenance recipes

Use `/schedule` (cloud routine) or a cron job running headless Claude:

- **Weekday repo sync check** (e.g. `0 9 * * 1-5`): `/sync-repos status`, flag repos whose HEAD is
  far ahead of `head_at_memory`, and suggest `/refresh-repo-memory`.
- **Weekly security sweep** (e.g. `0 10 * * 1`): `/security-audit --all`, report only new
  High/Critical findings.

## 6. Headless and CI usage

```bash
claude -p "/parallel-review forecasting" --output-format json > review.json
claude -p "Run python3 scripts/validate_workspace.py and summarize failures" --permission-mode plan
```

Use `--output-format json` (or `stream-json`) for machine-readable results, and keep CI runs
read-only (plan mode or a restricted `--allowedTools`) unless the job is meant to change code.

## 7. Building your own agents

For programmatic pipelines (batch evaluations, repo migrations, custom CI gates), the
**Claude Agent SDK** (Python/TypeScript) runs the same agent loop with your own tools and
permissions. It can reuse this workspace's `memory/repos/<name>/` files as context.
