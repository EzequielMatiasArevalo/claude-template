---
name: security-audit
description: Read-only security and supply-chain audit of a repo/ submodule or the whole workspace (secrets, dependencies, containers, CI, IaC, auth, ML/LLM risks), producing a severity-ranked remediation report. Use before major releases, when onboarding untrusted code, or for periodic reviews.
argument-hint: [repo-name | --all]
---
# Security and supply-chain audit

Target: `$ARGUMENTS` (`repo/<name>`, or every repo in `memory/repos.json` with `--all`).
Read-only. Never print secret values; report names and locations only.

1. **Automated scanners** (run whichever are installed; list the ones that weren't):
   - Secrets: `gitleaks detect --source <target> --no-banner --redact`
   - Python deps: `uv run pip-audit` or `pip-audit` (when a Python project is present)
   - Node deps: `<pm> audit --prod` (when a lockfile is present)
   - IaC, containers and CI: `checkov -d <target> --quiet` or `trivy config <target>`
   - Images (if built locally): `trivy image <image>`
2. **Deep review**: delegate to `security-auditor`. On monorepos, spawn one auditor per major
   package in parallel. Cover:
   - AuthN/AuthZ boundaries, IDOR, session and token handling
   - SQL, shell, template, SSRF, path traversal, unsafe deserialization (`pickle`, `yaml.load`,
     `torch.load` on untrusted input)
   - Cloud IAM least privilege, OIDC vs static keys, encryption, public storage and ingress
   - CI: workflow permissions, unpinned actions, secrets exposed to forked PRs
   - GenAI/ML: prompt injection through retrieved content, unvalidated tool execution, PII in
     logs or training data, untrusted model artifacts
3. **Report** (write `docs/security/audit-<repo>-<YYYY-MM-DD>.md` only if the user wants it
   saved; otherwise answer inline):
   - Risk posture and coverage (tools run vs skipped)
   - Findings table: `Severity | Category | Location | Exploit scenario | Remediation`
   - **Quick wins (< 1 hour)** vs **structural hardening**
4. Save recurring patterns as repo gotchas with `remember`.
