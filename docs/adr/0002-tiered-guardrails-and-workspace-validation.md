# 0002. Tiered command guardrails, read-side secret protection and self-validation

- **Status**: Accepted
- **Date**: 2026-11-26
- **Scope**: workspace

## Context

v0.1.0 hooks had a single tier: anything risky was hard-blocked. That stopped legitimate
operations such as `kubectl apply` in a dev cluster or a deliberate dbt full refresh. The file
guard only covered edits, so reading `.env` or a state backup depended on `permissions.deny`
globs alone. A wrong hook path in `settings.json` also blocked every tool call in one session
and went unnoticed until then. A sibling Antigravity port of this template had already
addressed these points.

## Options considered

1. **Keep a single deny tier**: simple, but over-blocks and pushes people to disable hooks.
2. **Move risky commands to `permissions.ask` only**: allow rules can override it, and it
   misses chained commands (`cd x && kubectl delete ...`).
3. **Two hook tiers plus a validator** (chosen).

## Decision

- `guard_bash.py` has a **deny** tier (exit 2: irreversible, secret-leaking, privilege
  escalation) and an **ask** tier (`permissionDecision: "ask"`: cluster or cloud mutations,
  dbt `--full-refresh`, non-dry-run `bq`, hard resets in `repo/`).
- `protect_files.py` also runs on **Read**: secrets, state and credentials are blocked for
  reading and writing, while lockfiles and `.git/` are blocked for writing only.
- `scripts/validate_workspace.py` (and `/validate-workspace`) checks frontmatter, hook wiring,
  script syntax and the memory registry, and runs 30 hook smoke tests. `bootstrap.sh` runs it.

## Consequences

- Fewer false blocks, and humans still confirm every high-impact action.
- Hooks are regression-tested. The validator caught a bypass on its first run:
  `git -C repo/x reset --hard` wasn't matched.
- Each new guard pattern needs a matching smoke-test case in the validator.
