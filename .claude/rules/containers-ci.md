---
paths:
  - "**/Dockerfile"
  - "**/Dockerfile.*"
  - "**/compose*.yml"
  - "**/compose*.yaml"
  - "**/docker-compose*.yml"
  - "**/.github/workflows/*.yml"
  - "**/.github/workflows/*.yaml"
  - "**/.gitlab-ci.yml"
  - "**/cloudbuild.yaml"
  - "**/buildspec.yml"
  - "**/azure-pipelines.yml"
---
# Containers and CI/CD rules

- **Dockerfiles**: multi-stage builds; pin base images by version and digest (never `:latest`);
  install dependencies from lockfiles in a cached layer before copying source; run as a non-root
  `USER`; keep a strict `.dockerignore` (`.git`, `.env*`, `.venv`, `node_modules`, credentials).
- **No secrets in layers**: never pass secrets via `ARG`/`ENV`. Use BuildKit secret mounts
  (`--mount=type=secret`) and runtime injection.
- **CI security**: minimal `permissions:` (`contents: read` by default in GitHub Actions); pin
  third-party actions to full commit SHAs; authenticate to AWS/GCP with OIDC / Workload Identity
  Federation, not long-lived keys.
- **Pipeline order**: fast fail (lint, typecheck, secret scan → unit tests → build and image
  scan → plan/deploy). Gate production deploys and `terraform apply` behind protected
  environments with human approval.
