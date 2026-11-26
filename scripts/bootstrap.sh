#!/usr/bin/env bash
# First-time setup after cloning this workspace.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

echo "==> Initializing submodules"
git submodule update --init --recursive

echo "==> Making hook and skill scripts executable"
chmod +x .claude/hooks/*.py .claude/skills/*/scripts/* scripts/*.sh 2>/dev/null || true

echo "==> Checking tools"
for t in git python3 gh uv ruff terraform tofu tflint checkov trivy gitleaks node pnpm go cargo dbt sqlfluff pre-commit; do
  if command -v "$t" >/dev/null 2>&1; then printf '  ok       %s\n' "$t"; else printf '  missing  %s\n' "$t"; fi
done
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' \
  || { echo "ERROR: python3 >= 3.11 is required by the hooks (tomllib)"; exit 1; }

if command -v pre-commit >/dev/null 2>&1; then
  echo "==> Installing pre-commit hooks"
  pre-commit install
fi

echo "==> Registered repos"
python3 - <<'EOF'
import json, pathlib
reg = json.loads(pathlib.Path("memory/repos.json").read_text())["repos"]
print("\n".join(f"  - {r['name']:20} {r['path']}  [{', '.join(r['stack'])}]" for r in reg) or "  (none yet; use /clone-repo <url>)")
EOF
echo "==> Validating workspace (agents, skills, rules, hooks, memory)"
python3 scripts/validate_workspace.py

echo "Done. Start Claude Code from this directory with: claude"
