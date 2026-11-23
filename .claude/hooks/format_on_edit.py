#!/usr/bin/env python3
"""PostToolUse auto-formatter.

Formats the edited file with the right tool if installed. Never fails the tool call:
formatting problems are reported as non-blocking feedback. Prefers the tool pinned in
the nearest project (uv run / local node_modules) when present.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def project_root(p: Path, markers: tuple[str, ...]) -> Path | None:
    for parent in [p.parent, *p.parents]:
        if any((parent / m).exists() for m in markers):
            return parent
    return None


def run(cmd: list[str], cwd: Path) -> tuple[int, str]:
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=45)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def commands_for(path: Path) -> tuple[list[list[str]], Path]:
    ext = path.suffix.lower()
    if ext in {".py", ".pyi"}:
        root = project_root(path, ("pyproject.toml", "ruff.toml", ".ruff.toml")) or path.parent
        if shutil.which("ruff"):
            base = ["ruff"]
        elif shutil.which("uv") and (root / "pyproject.toml").exists():
            base = ["uv", "run", "--quiet", "ruff"]
        else:
            return [], root
        return [[*base, "check", "--fix", "--quiet", str(path)],
                [*base, "format", "--quiet", str(path)]], root
    if ext in {".tf", ".tfvars"} or path.name.endswith(".tftest.hcl"):
        tool = shutil.which("terraform") or shutil.which("tofu")
        return ([[tool, "fmt", str(path)]] if tool else []), path.parent
    if ext in {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".json", ".css", ".scss",
               ".md", ".yaml", ".yml", ".html", ".vue", ".svelte"}:
        root = project_root(path, ("package.json",))
        if not root:
            return [], path.parent
        local = root / "node_modules" / ".bin" / "prettier"
        if local.exists():
            return [[str(local), "--write", "--log-level", "warn", str(path)]], root
        return [], root
    if ext == ".sql":
        root = project_root(path, (".sqlfluff", "dbt_project.yml"))
        if root and (root / ".sqlfluff").exists() and shutil.which("sqlfluff"):
            return [["sqlfluff", "fix", "--force", "--quiet", str(path)]], root
        return [], path.parent
    return [], path.parent


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    fp = (payload.get("tool_input") or {}).get("file_path")
    if not fp:
        return 0
    path = Path(fp)
    if not path.is_absolute():
        path = Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")) / path
    if not path.exists():
        return 0
    cmds, cwd = commands_for(path)
    problems = []
    for cmd in cmds:
        code, out = run(cmd, cwd)
        if code != 0 and out:
            problems.append(f"$ {' '.join(cmd)}\n{out[:1500]}")
    if problems:
        # Non-blocking: surface to Claude as context via JSON output.
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": "Formatter/linter reported issues:\n" + "\n\n".join(problems),
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
