#!/usr/bin/env python3
"""PreToolUse guard for Bash commands.

Catches what permission globs miss (pipes, `&&` chains, env-prefixed invocations) in two tiers:
  DENY -> exit 2: destructive, irreversible, privilege-escalating or secret-leaking commands.
  ASK  -> JSON permissionDecision "ask": high-blast-radius but legitimate operations that a
          human must confirm each time (overrides any allow rule).
Anything else falls through to the normal permission rules in .claude/settings.json.
"""
from __future__ import annotations

import json
import re
import sys

DENY: list[tuple[str, str]] = [
    (r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r)\s+(/|~|\$HOME|\.\.?/?)(\s|$)",
     "Recursive force-delete of a root, home or parent path."),
    (r"\b(terraform|tofu|terragrunt)\b[^|;&]*\b(apply|destroy)\b",
     "IaC apply/destroy must be run by a human or CI, never by Claude."),
    (r"\b(terraform|tofu)\b[^|;&]*\bstate\s+(rm|push|mv)\b",
     "Terraform/OpenTofu state mutation must be done by a human."),
    (r"\bgit\s+push\b[^|;&]*(\s--force(?!-with-lease)\b|\s-f\b)",
     "Force push is not allowed. Use a new branch or --force-with-lease after human approval."),
    (r"\bgit\s+push\b[^|;&]*\b(origin\s+)?(main|master|develop|release[/\w-]*)\b(\s|$)",
     "Direct push to a protected branch. Push a feature branch and open a PR/MR."),
    (r"\b(DROP\s+(TABLE|DATABASE|SCHEMA)|TRUNCATE\s+TABLE)\b",
     "Destructive SQL. Write it to a migration file for human review instead."),
    (r"\b(cat|less|more|head|tail|bat|cp|scp|base64|xxd|curl\b.*-d\s*@)\b[^|;&]*"
     r"(\.env(?!\.(example|sample|template))\b|\.tfstate\b|id_rsa|id_ed25519|\.pem\b|\.key\b|"
     r"credentials\.json|service-account[^\s]*\.json|\.aws/credentials|\.config/gcloud)",
     "Reading or exfiltrating secret, state or credential files is blocked."),
    (r"\bprintenv\s*($|[|;&>])|(^|[|;&]\s*)env\s*($|[|;&>])",
     "Dumping the full environment can leak secrets. Print specific variables instead."),
    (r"(curl|wget)[^|]*\|\s*(ba|z|da|k)?sh\b",
     "Piping remote scripts into a shell is blocked."),
    (r"\bchmod\s+(-R\s+)?777\b", "World-writable permissions are blocked."),
    (r"(^|[|;&]\s*)sudo\b", "Privilege escalation via sudo is blocked."),
]

ASK: list[tuple[str, str]] = [
    (r"\bgit\b(?=[^|;&]*\brepo/)[^|;&]*\b(reset\s+--hard|clean\s+-[a-zA-Z]*f)",
     "Destructive git operation inside a repo/ submodule: may discard work."),
    (r"\bkubectl\b[^|;&]*\b(delete|drain|apply|patch|replace|scale|rollout)\b",
     "Kubernetes cluster mutation."),
    (r"\bhelm\b[^|;&]*\b(install|upgrade|uninstall|rollback)\b",
     "Helm release mutation."),
    (r"\b(aws\s+s3\s+rm\b[^|;&]*--recursive|gsutil\s+(-m\s+)?rm\s+-r|gcloud\b[^|;&]*\bdelete\b"
     r"|aws\b[^|;&]*\b(delete|terminate)-)",
     "Cloud resource or recursive storage deletion."),
    (r"\bdbt\b[^|;&]*--full-refresh\b",
     "dbt --full-refresh rebuilds incremental tables (cost and downtime)."),
    (r"\bbq\b[^|;&]*\b(rm|query)\b(?![^|;&]*--dry_run)",
     "BigQuery mutation or non-dry-run query (can scan and bill large tables)."),
]


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    cmd = (payload.get("tool_input") or {}).get("command", "")
    if not cmd:
        return 0
    for pattern, reason in DENY:
        if re.search(pattern, cmd, flags=re.IGNORECASE):
            print(f"Blocked by .claude/hooks/guard_bash.py: {reason}\nCommand: {cmd}",
                  file=sys.stderr)
            return 2
    for pattern, reason in ASK:
        if re.search(pattern, cmd, flags=re.IGNORECASE):
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "ask",
                "permissionDecisionReason": f"guard_bash.py: {reason} Confirm before running.",
            }}))
            return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
