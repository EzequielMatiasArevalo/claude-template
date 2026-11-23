---
paths:
  - "**/*.tf"
  - "**/*.tfvars"
  - "**/*.hcl"
  - "**/terragrunt.hcl"
---
# Terraform / OpenTofu rules (AWS, GCP, agnostic)

- **Workflow**: `fmt -recursive` → `init -backend=false` + `validate` → `tflint` → security scan
  (`checkov -d .` or `trivy config .`) → `plan` (ask human). **Never run `apply`, `destroy`,
  `state rm/mv/push`, or `import` without explicit human instruction**. Hooks block apply/destroy.
- **Structure**: reusable modules in `modules/<name>` with `variables.tf`, `outputs.tf`,
  `versions.tf`, `README.md`; environments (`envs/dev|stg|prod`) compose modules. No logic
  duplicated across envs.
- **Versions**: pin `required_version` and providers (`~>` minor) in `versions.tf`; commit
  `.terraform.lock.hcl`.
- **State**: remote backend with locking (S3 + DynamoDB/`use_lockfile`, or GCS). Never commit
  `*.tfstate`, never read it into context.
- **Variables**: typed, with `description` and `validation` blocks where meaningful; secrets
  marked `sensitive = true` and sourced from Secrets Manager / Secret Manager, never tfvars.
- **Naming & tags/labels**: consistent `<org>-<env>-<component>`; mandatory tags (AWS
  `default_tags`) / labels (GCP) for owner, env, cost-center, managed-by=terraform.
- **Security defaults**: encryption at rest on, public access blocked (S3 Block Public Access,
  GCS uniform bucket-level access + public access prevention), least-privilege IAM (no `*:*`,
  no primitive roles `roles/owner|editor` on GCP), no `0.0.0.0/0` ingress except explicit LBs.
- **Changes that replace resources** (`-/+` in plan) on stateful resources (DBs, buckets,
  disks) must be called out explicitly to the human with mitigation (`lifecycle`,
  `moved {}` blocks, `prevent_destroy`).
- Prefer `for_each` over `count` for collections; use `moved {}` for refactors.
