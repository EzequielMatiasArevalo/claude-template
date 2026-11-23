---
name: tdd
description: Test-driven development loop (red → green → refactor) for Python, TypeScript, dbt or Terraform changes. Use when implementing a feature or fixing a bug where behavior can be specified by tests.
argument-hint: <behavior to implement or bug to fix>
---
# TDD loop

Goal: `$ARGUMENTS`

1. **Context.** Identify the repo (`repo/<name>`), read its memory `commands.md` for the exact
   single-test and suite commands, and find the existing tests nearest the code.
2. **Specify.** Write the acceptance criteria as a short list of observable behaviors,
   including edge cases. For a bug, first write a test that reproduces it.
3. **Red.** Add the smallest failing test. Run only that test and confirm it fails *for the
   expected reason* (not an import error or typo).
4. **Green.** Write the minimal code to pass. Re-run the single test, then the module's tests.
5. **Refactor.** Improve names and structure with tests green. Run lint, format and typecheck.
6. **Repeat** for the next criterion.
7. **Verify.** Run the full fast suite. Report the commands and their pass/fail output.

Stack notes:
- Python: `uv run pytest path/to/test_x.py::test_name -x -q`.
- TS: `<pm> vitest run path -t "name"` or `<pm> jest path -t "name"`.
- dbt: add a singular or generic test, then `dbt build --select <model>`.
- Terraform: `*.tftest.hcl` with `command = plan` assertions, then `terraform test`.

Never edit an existing test to match buggy behavior. If a test seems wrong, ask.
