#!/usr/bin/env python3
"""SessionStart hook: give Claude a snapshot of the workspace.

Prints (as additional context) the registered repos, their submodule state and whether
each has memory. Keeps output short so it doesn't bloat context.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR", Path(__file__).resolve().parents[2]))


def sh(*args: str) -> str:
    try:
        return subprocess.run(args, cwd=ROOT, capture_output=True, text=True,
                              timeout=10).stdout.rstrip()  # keep leading status flags
    except (OSError, subprocess.TimeoutExpired):
        return ""


def main() -> None:
    lines = ["## Workspace snapshot (from .claude/hooks/session_start.py)"]
    registry = ROOT / "memory" / "repos.json"
    repos = []
    if registry.exists():
        try:
            repos = json.loads(registry.read_text()).get("repos", [])
        except json.JSONDecodeError:
            lines.append("- WARNING: memory/repos.json is not valid JSON")
    status = {}
    for line in sh("git", "submodule", "status").splitlines():
        if not line.strip():
            continue
        # format: [ +-U]sha path (desc)
        flag, rest = line[:1], line[1:].split()
        if len(rest) >= 2:
            status[rest[1]] = {" ": "ok", "+": "pointer-changed", "-": "not-initialized",
                               "U": "conflict"}.get(flag, flag)
    if not repos and not status:
        lines.append("- No repos cloned yet. Use `/clone-repo <git-url>` to add one.")
    for r in repos:
        path = r.get("path", f"repo/{r['name']}")
        mem = ROOT / "memory" / "repos" / r["name"] / "MEMORY.md"
        lines.append(
            f"- **{r['name']}** ({', '.join(r.get('stack', [])) or 'unknown stack'}) "
            f"`{path}`: submodule {status.get(path, 'missing')}, "
            f"memory {'yes' if mem.exists() else 'MISSING (run /refresh-repo-memory)'}, "
            f"agent `repo-{r['name']}-expert`"
        )
    orphan = sorted(set(status) - {r.get("path", f"repo/{r['name']}") for r in repos})
    for p in orphan:
        lines.append(f"- `{p}` is a submodule without memory. Run `/refresh-repo-memory {Path(p).name}`.")
    if status and any(v == "not-initialized" for v in status.values()):
        lines.append("- Some submodules aren't checked out: `git submodule update --init --recursive`.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                             "additionalContext": "\n".join(lines)}}))


if __name__ == "__main__":
    main()
