---
name: validate-workspace
description: Validate this Claude Code workspace by checking agent/skill/rule frontmatter, settings.json and hook wiring, hook smoke tests on synthetic inputs, script syntax, and memory/repos.json integrity against the submodules. Use after editing anything in .claude/, memory/ or settings, or when hooks or skills misbehave.
---
# Validate workspace

From the workspace root:

1. **Structural checks and hook smoke tests**:
   ```bash
   python3 scripts/validate_workspace.py
   ```
   Exit 0 means no errors (warnings are listed). Exit 1 lists every error.
2. **Lint workspace Python** (if `ruff` is available):
   ```bash
   ruff check .claude scripts && ruff format --check .claude scripts
   ```
3. **Pre-commit** (if installed): `pre-commit run --all-files`.
4. **Report**: summarize the agents, skills, rules, hooks and repos checked, then fix every
   error. If a fix changes hook behavior, re-run step 1, since it exercises the hooks with
   dangerous and safe sample inputs.
