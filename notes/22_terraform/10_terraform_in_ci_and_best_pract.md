# Terraform in CI and Best Practices

## Summary

In teams, Terraform runs **in CI-CD, not from laptops**: pull requests show a plan, reviewers approve, and the merge applies exactly that plan with a dedicated identity. Add formatting, validation, linting, security and policy checks, and keep state small and protected.

## Key Concepts

| Stage | Checks |
|---|---|
| Pull request | fmt -check, validate, tflint, security scan (Checkov, Trivy), plan posted as a comment |
| Policy | OPA/Conftest, Sentinel or custom rules on the JSON plan |
| Approval | Reviewers read the plan, especially deletes and replaces |
| Apply | Saved plan applied after merge, by a CI identity via OIDC |
| Drift | Scheduled plan that alerts on changes |

**Best practices**

- Remote state with locking, split by environment and component
- Pin Terraform, providers and modules, commit the lock file
- Least privilege for the CI role, separate roles for plan (read) and apply (write)
- No secrets in code or tfvars, read from secret managers or generate with ephemeral values
- Consistent naming and labels or tags
- Small, frequent changes
- terraform test for modules

## Deep Dive

**The pull request workflow**

A change opens a pull request. CI runs fmt -check, validate, tflint and security scanning (Checkov or Trivy misconfiguration scanning), then plan for each affected root configuration, and posts the plan summary as a comment. Reviewers read the plan, not only the code: a one-line change can cause a replacement. After approval and merge, CI applies the saved plan from the pull request or re-plans and requires a match. Tools like Atlantis, HCP Terraform, Spacelift, env0 and Digger implement this workflow; GitHub Actions or GitLab CI can do it directly.

**Identities**

CI authenticates with OIDC federation: no stored keys. Use two roles per environment: a read-only plan role usable on pull requests (still careful, as plan can read secrets from data sources) and a write apply role usable only from the main branch in a protected environment. Least privilege is hard for Terraform because it manages IAM itself; at minimum, separate roles per environment and per component, and limit who can change the CI role's permissions.

**Policy as code**

Checks on the JSON plan enforce rules before apply: required labels, no public buckets, encryption with customer keys, allowed regions, approved machine types, no deletion of protected resources. Tools: OPA with Conftest, Sentinel in HCP Terraform, Checkov custom policies. Policy failures block the merge with a clear message. Cloud-level guardrails (AWS service control policies, GCP organization policies) remain as a backstop for anything created outside Terraform.

**Cost visibility**

Infracost estimates the monthly cost difference of a plan and comments it on the pull request, so reviewers see that a change adds a large cluster. Combined with required cost labels, this makes ownership and budgets visible early.

**Testing**

Static checks on every change. terraform test for modules with mocks. Ephemeral environments: apply to a sandbox project, run smoke checks (can the service account write to the bucket?), destroy. Post-apply checks in production: check blocks (Terraform 1.5) evaluate assertions on every plan and warn, for example that an endpoint answers or a certificate is not expiring.

**Day-two operations**

Provider and Terraform upgrades through dependency update pull requests, applied environment by environment. Nightly drift detection. Regular review of state sizes and plan times. Documentation generated from modules (terraform-docs). Clear ownership: CODEOWNERS for directories, so changes to IAM foundations need platform team review.

**Common best practices list**

Remote state with locking and versioning; split states; pinned versions and lock files; modules with secure defaults; no secrets in code; consistent naming and labels; prevent_destroy and deletion protection on data stores; applies only from CI; small changes; plans reviewed with attention to replace and delete; policy checks; drift detection; documented break-glass process.

**Gate on destructive changes in the JSON plan**

```python
plan = {"resource_changes": [
    {"address": "google_storage_bucket.raw", "change": {"actions": ["no-op"]}},
    {"address": "google_bigquery_table.orders", "change": {"actions": ["delete", "create"]}},
    {"address": "google_pubsub_topic.events", "change": {"actions": ["update"]}},
]}
destructive = [rc["address"] for rc in plan["resource_changes"] if "delete" in rc["change"]["actions"]]
print("needs extra approval:" if destructive else "ok", destructive)
```

**Output:** needs extra approval: ['google_bigquery_table.orders']. A replace appears as delete plus create in the JSON plan.

**Cost difference per pull request**

```sql
CREATE TABLE cost AS SELECT * FROM (VALUES ('google_container_node_pool.batch', 0.0, 612.0), ('google_bigquery_reservation.prod', 1460.0, 2920.0), ('google_storage_bucket.raw', 23.0, 23.0)) AS t(address, before_eur, after_eur);
SELECT SUM(after_eur - before_eur) AS monthly_increase, arg_max(address, after_eur - before_eur) AS biggest FROM cost;
```

**Result:** 2072.0 euros a month more, mostly from the BigQuery reservation. Illustrative prices; reviewers see the cost before approving.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| CI identity without keys | GitHub OIDC to an IAM role | Workload Identity Federation to a service account |
| Managed runs | HCP Terraform, CodeBuild | Infrastructure Manager, Cloud Build |
| Policy | Service control policies | Organization policy constraints |

## Examples

**GitHub Actions: plan on pull request (not run here)**

```text
name: terraform
on: [pull_request]
permissions:
  contents: read
  id-token: write
  pull-requests: write
jobs:
  plan:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: envs/prod
    steps:
      - uses: actions/checkout@v5
      - uses: hashicorp/setup-terraform@v3
        with:
          terraform_version: 1.14.0
      - run: terraform fmt -check -recursive
      - run: terraform init -input=false
      - run: terraform validate
      - run: terraform plan -input=false -out=tfplan
      - run: terraform show -json tfplan > plan.json
```

**Python: policy check on the JSON plan**

```python
plan = {"resource_changes": [
    {"address": "google_storage_bucket.raw", "type": "google_storage_bucket", "change": {"actions": ["create"], "after": {"labels": {"team": "data"}, "uniform_bucket_level_access": True}}},
    {"address": "google_storage_bucket.tmp", "type": "google_storage_bucket", "change": {"actions": ["create"], "after": {"labels": {}, "uniform_bucket_level_access": False}}},
]}
violations = []
for rc in plan["resource_changes"]:
    after = rc["change"]["after"] or {}
    if "team" not in after.get("labels", {}):
        violations.append(f"{rc['address']}: missing team label")
    if rc["type"] == "google_storage_bucket" and not after.get("uniform_bucket_level_access"):
        violations.append(f"{rc['address']}: uniform access disabled")
print(violations)
```

**Output:** ['google_storage_bucket.tmp: missing team label', 'google_storage_bucket.tmp: uniform access disabled']

**SQL: untagged resources by cost**

```sql
CREATE TABLE resources AS SELECT * FROM (VALUES ('bq:analytics', 'data', 420.0), ('gcs:tmp', NULL, 95.5), ('vm:test', NULL, 310.0)) AS t(id, team, monthly_eur);
SELECT COUNT(*) AS untagged, SUM(monthly_eur) AS eur FROM resources WHERE team IS NULL;
```

**Result:** 2 untagged resources costing 405.5 euros a month. Policy checks in CI stop this at the source.

## Common Pitfalls

- Applying from laptops with personal admin credentials
- Applying a fresh plan after merge instead of the reviewed one
- CI role with owner or administrator rights everywhere
- Huge plans nobody can review

## Interview Questions

**1. How do you run Terraform in a team?**

Pull request with plan and checks, review, then apply the saved plan from CI with an OIDC identity and least privilege.

**2. How do you enforce standards such as tags or encryption?**

Modules with secure defaults plus policy checks on the plan in CI, and cloud organization policies as a backstop.

**3. How do you keep plans fast and safe?**

Split state by component and environment, small changes, pinned versions.

## Interview Answers in Depth

**Describe a production-grade Terraform workflow.**

**Strong answer:** Pull requests trigger fmt, validate, tflint, security scans and plans per affected configuration, with plan and cost comments. Policy checks on the JSON plan enforce labels, encryption and no unapproved deletes. After review, CI applies the saved plan with an OIDC apply role in a protected environment. State is remote, locked, versioned and split. Nightly plans detect drift. Upgrades come through automated pull requests.

**Follow-up: how do you handle an emergency change?** Break-glass access with audit, then codify the change immediately and confirm with a clean plan.

**How do you stop someone from creating a public bucket?**

**Strong answer:** Module defaults that block public access, a plan policy that fails on it, and an organization policy that forbids it in the cloud, so it fails even outside Terraform.

**What do you look for when reviewing a plan?**

**Strong answer:** Replacements and deletions of stateful resources, IAM changes, network exposure, and unexpected changes that suggest drift or wrong environment.

**Trap:** reviewing only the code diff and skipping the plan.

## Links

- GitHub Actions
- IAM and Service Accounts
