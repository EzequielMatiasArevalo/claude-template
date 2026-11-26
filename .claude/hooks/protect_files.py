#!/usr/bin/env python3
"""PreToolUse guard for Read / Edit / Write / MultiEdit / NotebookEdit.

- Secrets, Terraform state, keys and cloud credentials: blocked for READ and WRITE.
- Git internals and lockfiles: blocked for WRITE only (regenerate lockfiles with the tool).
Exit 2 blocks the call and tells Claude why. `.env.example`-style templates are allowed.
"""
from __future__ import annotations

import fnmatch
import json
import os
import sys

SECRET_OR_STATE: list[tuple[str, str]] = [
    ("*/.env", "Secrets file"),
    ("*/.env.*", "Secrets file (use .env.example for templates)"),
    ("*.tfstate", "Terraform state is managed by the backend"),
    ("*.tfstate.*", "Terraform state backup/lock is managed by the backend"),
    ("*.pem", "Key material"),
    ("*.key", "Key material"),
    ("*/id_rsa*", "SSH key material"),
    ("*/id_ed25519*", "SSH key material"),
    ("*credentials*.json", "Credentials"),
    ("*service-account*.json", "Cloud service-account key"),
    ("*/.aws/credentials", "AWS credentials"),
    ("*/.config/gcloud/*", "GCP gcloud credentials/config"),
]
WRITE_ONLY: list[tuple[str, str]] = [
    ("*/.git/*", "Git internals"),
    ("*/uv.lock", "Lockfile: regenerate with `uv lock`"),
    ("*/poetry.lock", "Lockfile: regenerate with `poetry lock`"),
    ("*/pdm.lock", "Lockfile: regenerate with `pdm lock`"),
    ("*/package-lock.json", "Lockfile: regenerate with `npm install`"),
    ("*/pnpm-lock.yaml", "Lockfile: regenerate with `pnpm install`"),
    ("*/yarn.lock", "Lockfile: regenerate with `yarn install`"),
    ("*/bun.lock", "Lockfile: regenerate with `bun install`"),
    ("*/bun.lockb", "Lockfile: regenerate with `bun install`"),
    ("*/.terraform.lock.hcl", "Lockfile: regenerate with `terraform init -upgrade`"),
]
ALLOW_SUFFIXES = (".env.example", ".env.sample", ".env.template")


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    tool = payload.get("tool_name") or ""
    ti = payload.get("tool_input") or {}
    path = ti.get("file_path") or ti.get("notebook_path") or ""
    if not path:
        return 0
    norm = "/" + os.path.normpath(os.path.expanduser(path)).lstrip("/")
    if norm.endswith(ALLOW_SUFFIXES):
        return 0
    rules = SECRET_OR_STATE if tool == "Read" else SECRET_OR_STATE + WRITE_ONLY
    for pattern, reason in rules:
        if fnmatch.fnmatch(norm, pattern):
            print(f"Blocked by .claude/hooks/protect_files.py ({tool or 'tool'}): {reason}: {path}",
                  file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
