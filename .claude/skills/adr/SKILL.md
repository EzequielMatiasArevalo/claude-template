---
name: adr
description: Write an Architecture Decision Record capturing context, options, decision and consequences. Use when choosing between technologies or designs, or when the user asks to document a decision.
argument-hint: <decision title> [repo-name]
---
# ADR

Decision: `$ARGUMENTS`.

1. Location: the repo's ADR folder if it has one (`docs/adr`, `docs/decisions`, `adr/`),
   otherwise `docs/adr/` in this workspace for cross-repo decisions.
2. Number = highest existing + 1, zero-padded to 4 digits. File name `NNNN-kebab-title.md`.
3. Copy `docs/adr/0000-template.md` and fill it in. Delegate option analysis to `architect`
   when the trade-offs are non-trivial. Include at least two real options and the
   "do nothing" baseline when relevant.
4. Status starts as `Proposed`; only the human marks it `Accepted`.
5. If it supersedes an ADR, update the old one's status to `Superseded by NNNN`.
6. Save a one-line pointer with `remember` in the affected repo's memory (type `decision`).
