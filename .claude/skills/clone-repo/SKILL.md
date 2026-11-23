---
name: clone-repo
description: Add a git repository to this workspace as a submodule under repo/<name> and automatically generate its agent memory (memory/repos/<name>/), a path-scoped rule (.claude/rules/repo-<name>.md) and a repo expert subagent (repo-<name>-expert). Use when the user wants to clone, add, import, onboard or integrate a repository.
argument-hint: <git-url|local-path> [name] [branch]
---
# Clone repo and generate its memory

Arguments: `$ARGUMENTS` → `<git-url|local-path> [name] [branch]`. If no URL was given, ask for
it. Don't guess.

Run every command from the workspace root (`git rev-parse --show-toplevel`).
`SK=.claude/skills/clone-repo/scripts`.

## 1. Add the submodule

```bash
bash $SK/clone_repo.sh <url> [name] [branch]
```
- On success the last line is `OK name=<name> path=repo/<name> branch=... commit=...`.
  Use that `name` from here on.
- On exit 66 (already exists), stop and offer `/refresh-repo-memory <name>`.
- On an auth failure, tell the user to configure SSH keys or a credential helper. Never put
  tokens in the URL (the script rejects them).

## 2. Detect the stack (deterministic)

```bash
mkdir -p .claude/tmp && python3 $SK/detect_stack.py repo/<name> > .claude/tmp/detect-<name>.json
```

## 3. Scaffold memory, rule, expert agent and registry

```bash
python3 $SK/scaffold_memory.py --name <name> --detect .claude/tmp/detect-<name>.json --url <url> [--branch <branch>]
```
This writes `memory/repos/<name>/{MEMORY,overview,commands,architecture,conventions,gotchas,domain}.md`,
`.claude/rules/repo-<name>.md`, `.claude/agents/repo-<name>-expert.md`, and upserts
`memory/repos.json`.

## 4. Deep analysis (subagent)

Delegate to the **`repo-cartographer`** subagent with this prompt (fill in values):

> Analyze `repo/<name>`. Stack detection JSON: `.claude/tmp/detect-<name>.json` (read it).
> Return the report in your standard sections.

For large repos (> 5k files or a monorepo), also run parallel cartographer passes per major
top-level directory and merge the results.

## 5. Write the memory from the report

Edit the fact files in `memory/repos/<name>/` with the cartographer's findings:

| Report section | File |
|---|---|
| Overview → purpose | `overview.md` (replace `_pending analysis_`) |
| Commands | `commands.md` (mark verified vs inferred) |
| Architecture | `architecture.md` (add a mermaid diagram if it helps) |
| Conventions | `conventions.md` |
| Gotchas | `gotchas.md` |
| Domain, Ownership & Links | `domain.md` |

Rules:
- When you edit a fact file by hand, set its frontmatter `source: auto` to `source: curated`
  so future refreshes keep it. Update `updated:`.
- Keep each file focused and under ~80 lines; split into new fact files if needed and add them
  to `MEMORY.md`.
- Update `.claude/rules/repo-<name>.md` "Key commands" with the **verified** commands and a
  one-sentence purpose. Keep the rule under ~40 lines, since it is loaded into context. Mark
  it `source: curated`.
- Add the expert's specialties (e.g. "forecasting with statsforecast on BigQuery") to the
  `description` of `.claude/agents/repo-<name>-expert.md` so delegation triggers well.
- **No secrets, tokens, real hostnames from .env, customer data or PII** in memory.
- Put open questions in `gotchas.md` under `## Open questions` and show them to the user.

## 6. Optional verification (ask first)

Offer to run the repo's setup and fast test command to confirm `commands.md`. On success,
mark those commands `verified (<date>)`.

## 7. Finish

```bash
rm -f .claude/tmp/detect-<name>.json
git status --short
```
Report to the user: name, path, branch and commit, detected stack, the files created, open
questions, and a suggested commit (don't commit unless asked):
`git add .gitmodules repo/<name> memory/ .claude/rules/repo-<name>.md .claude/agents/repo-<name>-expert.md && git commit -m "feat(repo): add <name> submodule with agent memory"`.

Remind the user to restart Claude Code, or run `/agents`, so the new expert agent is picked up.
