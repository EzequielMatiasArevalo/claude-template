---
name: iac-change
description: Safe workflow for Terraform/OpenTofu changes on AWS or GCP. Covers design, code, static checks, security scan, and a human-approved plan with a risk summary. Never applies. Use for any infrastructure change or plan review.
argument-hint: <infrastructure change description | path to plan output>
---
# IaC change

Request: `$ARGUMENTS`. Follow `.claude/rules/terraform.md`. Delegate implementation or review
depth to `iac-engineer`, and security to `security-auditor`.

1. **Scope.** Identify the repo, environment(s) and root module dir(s) from repo memory.
   Confirm the target env with the user if ambiguous. Treat prod as read-only unless told otherwise.
2. **Design.** List the resources to add, change or remove, IAM and network exposure changes,
   and the data-loss risk. For large changes, get an `architect` review or write an ADR.
3. **Implement** in modules, with typed and validated variables, tags/labels, encryption,
   least-privilege IAM, and `moved {}` blocks for renames.
4. **Static checks** (no credentials needed):
   ```bash
   terraform fmt -recursive
   terraform -chdir=<dir> init -backend=false && terraform -chdir=<dir> validate
   tflint --chdir=<dir> --recursive        # if installed
   checkov -d <dir> --quiet || trivy config <dir>   # if installed
   ```
5. **Plan** needs human approval (credentials and backend):
   `terraform -chdir=<dir> plan -out=tfplan -lock-timeout=60s`, then
   `terraform -chdir=<dir> show -no-color tfplan > plan.txt`. Never print secrets.
6. **Risk summary** for the human:
   - Counts: add / change / **destroy** / **replace**
   - Stateful replacements (DBs, buckets, disks, KMS keys) ⇒ **STOP** and propose a mitigation
   - IAM or policy broadening, public exposure, security group or firewall changes
   - Cost-relevant changes (instance sizes, NAT, egress, managed services)
7. **Apply is out of scope.** Hand off to CI or a human with the exact command and the
   checklist above.
