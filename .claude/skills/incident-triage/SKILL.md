---
name: incident-triage
description: Structured triage for production incidents, data incidents, broken pipelines or failing CI/CD covering blast radius, timeline, safe reversible mitigations before deep debugging, recovery/backfill, and a blameless postmortem. Use during outages, bad-data events, failing jobs or broken deploys.
argument-hint: <symptom or alert> [repo-name]
---
# Incident triage and postmortem

Incident: `$ARGUMENTS`. Limit the damage first. Never run destructive or production-mutating
commands without explicit human approval; propose them instead.

1. **Scope**
   - What is impacted (service, SLA, dashboard, data mart, model), for whom, and since when
     (UTC and local)? Severity: user-facing or data-correctness impact sets priority.
   - Recent changes first: `git -C repo/<name> log --oneline --since="48 hours ago"`, recent
     deploys, config or feature-flag flips, upstream schema changes. Check
     `memory/repos/<name>/gotchas.md`.
2. **Mitigate before root-causing**: propose reversible options for a human to run, such as a
   rollback, disabling a feature flag, shifting traffic, or pausing a downstream DAG so bad data
   stops spreading.
3. **Root cause**: delegate reproduction to `debugger`, infra or CI to `devops-sre`, pipelines to
   `data-engineer`. Require a minimal reproduction, and a regression test for any code fix.
4. **Recovery**: for data and ML incidents, list affected downstream tables, features and models,
   plus the idempotent backfill steps and `/data-quality` checks that prove recovery.
5. **Postmortem** (blameless): Summary, Impact, Timeline, Root cause, What went well, What went
   wrong, Action items (owner, due date, test or alert that prevents recurrence). Save durable
   operational lessons with `remember` (type `gotcha`).
