#!/usr/bin/env python3
"""PreToolUse guard for Bash commands.

Blocks destructive / irreversible / secret-leaking commands that permission globs
can miss (pipes, `&&` chains, env-prefixed invocations). Exit code 2 blocks the call
and feeds stderr back to Claude.
"""
from __future__ import annotations

import json
import re
import sys

BLOCK: list[tuple[str, str]] = [
    (r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r)\s+(/|~|\$HOME|\.\.?/?)(\s|$)",
     "Recursive force-delete of a root/home/parent path."),
    (r"\b(terraform|tofu|terragrunt)\b[^|;&]*\b(apply|destroy)\b",
     "IaC apply/destroy must be run by a human (CI or terminal), never by Claude."),
    (r"\bterraform\b[^|;&]*\bstate\s+(rm|push|mv)\b",
     "Terraform state mutation must be done by a human."),
    (r"\bgit\s+push\b[^|;&]*(\s--force(?!-with-lease)\b|\s-f\b)",
     "Force push is not allowed. Use a new branch or --force-with-lease after human approval."),
    (r"\bgit\s+push\b[^|;&]*\b(origin\s+)?(main|master|develop|release[/\w-]*)\b(\s|$)",
     "Direct push to a protected branch. Push a feature branch and open a PR/MR."),
    (r"\bgit\s+(reset\s+--hard|clean\s+-[a-zA-Z]*f)\b.*\brepo/",
     "Destructive git op on a submodule. Ask the human first."),
    (r"\bkubectl\b[^|;&]*\b(delete|drain|apply)\b",
     "Cluster mutations require a human."),
    (r"\b(aws\s+s3\s+rm\b[^|;&]*--recursive|gsutil\s+(-m\s+)?rm\s+-r|gcloud\b[^|;&]*\bdelete\b)",
     "Cloud resource/data deletion requires a human."),
    (r"\b(DROP\s+(TABLE|DATABASE|SCHEMA)|TRUNCATE\s+TABLE)\b",
     "Destructive SQL. Write it to a migration file for human review instead."),
    (r"\b(cat|less|more|head|tail|bat|cp|scp|curl\b.*-d\s*@)\b[^|;&]*(\.env(?!\.(example|sample|template))\b|\.tfstate\b|id_rsa|id_ed25519|\.pem\b|credentials\.json|service-account[^\s]*\.json)",
     "Reading/exfiltrating secret material is blocked."),
    (r"\bprintenv\s*($|[|;&>])|(^|[|;&]\s*)env\s*($|[|;&>])",
     "Dumping the full environment can leak secrets. Print specific variables instead."),
    (r"curl[^|]*\|\s*(ba|z)?sh\b|wget[^|]*\|\s*(ba|z)?sh\b",
     "Piping remote scripts into a shell is blocked."),
    (r"\bchmod\s+(-R\s+)?777\b", "World-writable permissions are blocked."),
]


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    cmd = (payload.get("tool_input") or {}).get("command", "")
    if not cmd:
        return 0
    for pattern, reason in BLOCK:
        if re.search(pattern, cmd, flags=re.IGNORECASE):
            print(f"Blocked by .claude/hooks/guard_bash.py: {reason}\nCommand: {cmd}",
                  file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
