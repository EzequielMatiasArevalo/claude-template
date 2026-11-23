---
name: remember
description: Save a durable, non-obvious fact to agent memory, either a specific repo's memory (memory/repos/<name>/) or workspace memory (memory/). Use when the user says "remember", when a repo expert reports Memory candidates, or after discovering a working command, a trap, or a design reason worth keeping.
argument-hint: [repo-name|workspace] <fact>
---
# Remember

Input: `$ARGUMENTS`. Decide the target:
- A repo name from `memory/repos.json`, or a fact clearly about one repo → `memory/repos/<name>/`.
- Otherwise (team preference, cross-repo fact) → `memory/` (index `memory/MEMORY.md`).

Steps:
1. **Filter.** Only save facts that are durable and **not** derivable from the code, README
   or git history. Examples worth keeping: a command that works and its prerequisites, a
   trap, the reason behind a design choice, an owner or contact, an external dashboard or
   runbook URL. If the fact doesn't qualify, tell the user why and stop.
2. **No secrets, tokens, credentials, customer data or PII**. Refuse and explain if present.
3. **Dedupe.** Read the target `MEMORY.md` and the related fact files. If one covers it,
   update that file instead of adding a new one. If an existing fact is now wrong, fix or
   delete it.
4. Small facts can go as a bullet in the matching file (commands/gotchas/conventions/...).
   For a distinct topic, create `<kebab-slug>.md`:
   ```markdown
   ---
   name: <kebab-slug>
   description: <one line used to decide relevance>
   metadata:
     type: commands | architecture | conventions | gotcha | decision | domain | reference | feedback
     source: curated
     updated: <YYYY-MM-DD>
   ---
   <the fact. For decisions or feedback add **Why:** and **How to apply:** lines.>
   ```
   Then add `- [Title](<slug>.md): <hook>` to the target `MEMORY.md`.
5. Mark any file you edited `source: curated` and bump `updated`. Use absolute dates.
6. If the fact changes how to work in the repo every time (e.g. the test command), also
   update the "Key commands" section of `.claude/rules/repo-<name>.md`.
7. Confirm in one line what you saved and where.
