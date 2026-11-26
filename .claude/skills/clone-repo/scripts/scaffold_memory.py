#!/usr/bin/env python3
"""Generate per-repo agent memory, a path-scoped rule and an expert subagent.

Usage:
  scaffold_memory.py --name <name> --detect <detect.json> [--url URL] [--branch BR] [--refresh]

Creates (relative to the workspace root):
  memory/repos/<name>/MEMORY.md + fact files      (index + one fact per file)
  .claude/rules/repo-<name>.md                    (auto-loads for repo/<name>/**)
  .claude/agents/repo-<name>-expert.md            (repo-scoped subagent)
  memory/repos.json                               (registry entry upserted)

Files created by this script carry `source: auto` in their frontmatter. With --refresh,
only `source: auto` files are regenerated; anything a human or agent curated
(`source: curated`) is left untouched.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

TODAY = date.today().isoformat()


def workspace_root() -> Path:
    out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit("ERROR: run inside the workspace git repository")
    return Path(out.stdout.strip())


def is_auto(p: Path) -> bool:
    if not p.exists():
        return True
    head = p.read_text(errors="replace")[:600]
    return bool(re.search(r"^\s*source:\s*auto\s*$", head, flags=re.M))


def write(p: Path, content: str, refresh: bool, written: list[str], skipped: list[str]) -> None:
    if p.exists() and not (refresh and is_auto(p)):
        skipped.append(str(p))
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content)
    written.append(str(p))


def fact(name: str, description: str, ftype: str, body: str) -> str:
    return (f"---\nname: {name}\ndescription: {description}\nmetadata:\n  type: {ftype}\n"
            f"  source: auto\n  updated: {TODAY}\n---\n\n{body.strip()}\n")


def bullets(items, empty="_none detected_") -> str:
    items = list(items)
    return "\n".join(f"- {i}" for i in items) if items else empty


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--detect", required=True, help="JSON file from detect_stack.py")
    ap.add_argument("--url", default="")
    ap.add_argument("--branch", default="")
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()

    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", a.name):
        sys.exit(f"ERROR: invalid name {a.name!r}")
    root = workspace_root()
    d = json.loads(Path(a.detect).read_text())
    name, rpath = a.name, f"repo/{a.name}"
    url = re.sub(r"//[^/@]+@", "//", a.url or d.get("remote", ""))
    branch = a.branch or d.get("default_branch", "")
    stack = d.get("stack", [])
    mem = root / "memory" / "repos" / name
    written: list[str] = []
    skipped: list[str] = []

    # ---------- fact files ----------
    langs = ", ".join(f"{k} ({v})" for k, v in d.get("languages", {}).items())
    overview = fact(
        f"{name}-overview", f"What {name} is, its stack and where it lives", "repo-overview", f"""
# {name}: overview

- **Path**: `{rpath}` (git submodule) | **Remote**: `{url or 'local'}` | **Branch**: `{branch}`
- **Cloned**: {TODAY} at `{d.get('head', '?')}`; last upstream commit {d.get('last_commit_date', '?')},
  {d.get('commit_count', '?')} commits, {d.get('file_count', '?')} files.
- **Stack**: {', '.join(stack) or 'unknown'}
- **Languages (file count)**: {langs or 'n/a'}
- **ML libs**: {', '.join(d.get('ml_libs', [])) or '-'} | **GenAI libs**: {', '.join(d.get('genai_libs', [])) or '-'} | **DS libs**: {', '.join(d.get('ds_libs', [])) or '-'} | **Data libs**: {', '.join(d.get('data_libs', [])) or '-'}
- **Top-level dirs**: {', '.join(f'`{x}`' for x in d.get('top_level_dirs', [])) or '-'}
- **Repo docs**: {', '.join(f'`{x}`' for x in d.get('docs', [])) or 'none'}

<!-- purpose: filled by repo-cartographer -->
**Purpose**: _pending analysis_
""")
    cmd_lines = [f"`{k}`: `{v}`  (inferred)" for k, v in d.get("commands", {}).items()]
    commands = fact(
        f"{name}-commands", f"How to set up, lint, test, build and run {name}", "commands", f"""
# {name}: commands

Run from `{rpath}/`. Commands marked _inferred_ came from manifests; confirm before relying on them.

{bullets(cmd_lines)}

**Task runners**: {', '.join(d.get('task_runners', [])) or '-'}
**Make targets**: {', '.join(d.get('tools', {}).get('make_targets', [])) or '-'}
**Tooling**: {json.dumps({k: v for k, v in d.get('tools', {}).items() if k != 'make_targets'})}
**CI**: {', '.join(f'`{x}`' for x in d.get('ci', [])) or 'none'} | **Containers**: {', '.join(f'`{x}`' for x in d.get('containers', [])) or 'none'} | **pre-commit**: {d.get('pre_commit')}
**Env template**: {', '.join(d.get('env_example', [])) or 'none'} (never read real `.env` files)
""")
    pending = "_pending analysis by repo-cartographer_"
    architecture = fact(f"{name}-architecture", f"Modules, entrypoints and data flow of {name}",
                        "architecture", f"# {name}: architecture\n\n{pending}\n")
    conventions = fact(f"{name}-conventions", f"Code, test, branch and commit conventions in {name}",
                       "conventions", f"# {name}: conventions\n\n**Recent commits** (style reference):\n\n"
                       + bullets(f"`{c}`" for c in d.get("recent_commits", [])[:10]) + f"\n\n{pending}\n")
    gotchas = fact(f"{name}-gotchas", f"Traps, required services/env vars and quirks of {name}",
                   "gotchas", f"# {name}: gotchas\n\n{pending}\n")
    domain = fact(f"{name}-domain", f"Business/ML/data/infra domain knowledge for {name}",
                  "domain", f"# {name}: domain\n\n{pending}\n")

    files = {"overview.md": overview, "commands.md": commands, "architecture.md": architecture,
             "conventions.md": conventions, "gotchas.md": gotchas, "domain.md": domain}
    for fn, content in files.items():
        write(mem / fn, content, a.refresh, written, skipped)

    index = f"""# {name}: memory index

Agent memory for `{rpath}`. One fact per file; this index lists them. Add facts with the
`remember` skill; refresh auto facts with `/refresh-repo-memory {name}`.

- [Overview](overview.md): what it is, stack, layout
- [Commands](commands.md): setup, lint, test, build, run
- [Architecture](architecture.md): modules, entrypoints, data flow
- [Conventions](conventions.md): style, tests, branches, commits
- [Gotchas](gotchas.md): traps, env vars, required services
- [Domain](domain.md): business / ML / data / infra knowledge
"""
    idx = mem / "MEMORY.md"
    if not idx.exists():
        idx.parent.mkdir(parents=True, exist_ok=True)
        idx.write_text(index)
        written.append(str(idx))
    else:
        skipped.append(str(idx))

    # ---------- path-scoped rule ----------
    key_cmds = "\n".join(f"- {k}: `{v}`" for k, v in list(d.get("commands", {}).items())[:8]) or "- see commands.md"
    rule = f"""---
paths:
  - "{rpath}/**"
source: auto
---
# Repo context: {name}

You are working inside `{rpath}` ({', '.join(stack) or 'unknown stack'}).

- Read `memory/repos/{name}/MEMORY.md` and the linked facts before non-trivial work.
- Run commands from `{rpath}/` using this repo's toolchain. Repo-local CLAUDE.md /
  AGENTS.md / CONTRIBUTING.md take precedence over workspace rules.
- Commit inside the submodule on a feature branch (never on `{branch or 'the default branch'}`).
- For deep or multi-step work in this repo, delegate to the `repo-{name}-expert` subagent.
- Save new durable learnings with the `remember` skill (target: `{name}`).

Key commands (inferred; see memory for verified ones):
{key_cmds}
"""
    write(root / ".claude" / "rules" / f"repo-{name}.md", rule, a.refresh, written, skipped)

    # ---------- expert subagent ----------
    specialist = []
    if {"terraform", "aws", "gcp", "terragrunt"} & set(stack): specialist.append("iac-engineer")
    if "ml" in stack: specialist.append("ml-engineer")
    if "data-science" in stack: specialist.append("data-scientist")
    if {"dbt", "spark", "sql", "data-engineering", "airflow"} & set(stack): specialist.append("data-engineer")
    if "genai" in stack: specialist.append("ai-agent-engineer")
    if d.get("containers") or d.get("ci") or {"kubernetes", "helm"} & set(stack):
        specialist.append("devops-sre")
    if {"terraform", "aws", "gcp", "dbt", "spark", "ml", "genai"} & set(stack):
        specialist.append("finops-cost-reviewer")
    agent = f"""---
name: repo-{name}-expert
description: Expert on the {name} repository ({', '.join(stack) or 'code'}) at {rpath}. Use for questions, investigations, plans and changes scoped to {name}; it loads that repo's memory first.
tools: Read, Grep, Glob, Bash, Edit, Write
model: sonnet
source: auto
---
You are the resident expert for `{rpath}`.

Before answering or changing anything:
1. Read `memory/repos/{name}/MEMORY.md` and every fact file it links.
2. Read the repo's own CLAUDE.md / AGENTS.md / README / CONTRIBUTING if present.
3. Work only inside `{rpath}/` and run commands from there with the repo's toolchain.

While working:
- Follow the repo's conventions over generic ones; follow the workspace rules in
  `.claude/rules/` for anything the repo doesn't specify.
- Verify with the repo's lint/type/test commands before reporting done; report real output.
- Never commit on `{branch or 'the default branch'}`, never push, never apply infrastructure.
{('- For specialist depth, recommend the main agent involve: ' + ', '.join(specialist)) if specialist else ''}

When you discover a durable, non-obvious fact (a command that actually works, a trap, a
design reason), report it under a final **Memory candidates** heading so the main agent can
save it with the `remember` skill. Never include secrets or PII.
"""
    write(root / ".claude" / "agents" / f"repo-{name}-expert.md", agent, a.refresh, written, skipped)

    # ---------- registry ----------
    reg_path = root / "memory" / "repos.json"
    reg = json.loads(reg_path.read_text()) if reg_path.exists() else {"repos": []}
    entry = next((r for r in reg["repos"] if r["name"] == name), None)
    new = {"name": name, "path": rpath, "url": url, "branch": branch, "stack": stack,
           "added": entry.get("added", TODAY) if entry else TODAY, "memory_updated": TODAY,
           "head_at_memory": d.get("head", "")}
    reg["repos"] = [r for r in reg["repos"] if r["name"] != name] + [new]
    reg["repos"].sort(key=lambda r: r["name"])
    reg_path.write_text(json.dumps(reg, indent=2) + "\n")
    written.append(str(reg_path))

    print(json.dumps({"name": name, "written": [str(Path(p).relative_to(root)) for p in written],
                      "kept_curated": [str(Path(p).relative_to(root)) for p in skipped]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
