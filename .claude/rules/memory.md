---
paths:
  - "memory/**"
---
# Memory rules

- One fact per file with frontmatter (`name`, `description`, `metadata.type`: `repo-overview |
  architecture | commands | conventions | gotcha | decision | domain | reference`).
- `MEMORY.md` is the index: one line per fact, `- [Title](file.md) - hook`. Keep it < 150 lines.
- Store only durable, non-obvious knowledge: how to build/test, why things are the way they
  are, traps, owners, external links. Don't duplicate code, READMEs or git history.
- Convert relative dates to absolute (YYYY-MM-DD). Delete facts proven wrong; update instead
  of duplicating.
- **Never** store secrets, tokens, credentials, customer data or PII.
