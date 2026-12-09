# Project 6: End-to-End Cloud Platform with Terraform

## Goal

Deploy a small but complete **data platform in the cloud with Terraform**: storage zones, a warehouse dataset, service identities with least privilege, a scheduled pipeline, monitoring and a budget alert, with **separate dev and prod environments** and a CI workflow that runs plan on pull requests. The project shows that you can take a pipeline from a laptop to a secure, repeatable cloud setup and control its cost.

**Requirements**

- Everything created by code, nothing by hand in the console
- Two environments with the same modules and different variables
- No long-lived keys: CI uses OIDC federation, jobs use roles or service accounts
- A monthly budget with alerts; resources tagged or labeled with owner and environment

## Architecture

| Component | AWS | GCP |
|---|---|---|
| Raw and curated storage | S3 buckets with versioning, encryption, public access block, lifecycle | Cloud Storage buckets with uniform access, lifecycle |
| Warehouse | Glue Data Catalog and Athena, or Redshift Serverless | BigQuery datasets |
| Compute | Glue jobs or ECS tasks | Cloud Run jobs or Dataflow |
| Schedule | EventBridge Scheduler or MWAA | Cloud Scheduler or Managed Airflow |
| Identity | IAM roles for jobs, OIDC role for CI | Service accounts, Workload Identity Federation for CI |
| Monitoring and cost | CloudWatch alarms, AWS Budgets | Cloud Monitoring alerts, billing budgets |
| Terraform state | S3 backend with state locking | Cloud Storage backend |

## Tech Stack

| Tool | Purpose |
|---|---|
| Terraform | Infrastructure as code, modules per component |
| GitHub Actions | fmt, validate, plan on pull requests; apply after approval |
| tflint and a policy checker | Lint and enforce rules such as tags and encryption |
| Python or SQL job | The pipeline itself, packaged in a container |

## Steps

1. Create the remote state backend and a module for storage.
1. Add the warehouse, identities and the pipeline job as modules.
1. Create dev and prod folders that call the modules with different variables.
1. Add CI: fmt, validate, tflint and plan on pull requests; apply on merge with approval for prod.
1. Add budget alerts, tags and monitoring, then run the pipeline end to end.
1. Destroy dev when not in use to save cost.

**Terraform: a storage module (AWS)**

```text
variable "env" { type = string }
variable "owner" { type = string }

resource "aws_s3_bucket" "raw" {
  bucket = "example-${var.env}-raw"
  tags   = { env = var.env, owner = var.owner, zone = "raw" }
}

resource "aws_s3_bucket_versioning" "raw" {
  bucket = aws_s3_bucket.raw.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_public_access_block" "raw" {
  bucket                  = aws_s3_bucket.raw.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
```

**Note:** not run. Terraform is not installed here and nothing was deployed. Check resource arguments against the current provider documentation.

**Python: a policy check on a Terraform plan (as JSON)**

```python
plan = {"resource_changes": [
    {"address": "aws_s3_bucket.raw", "type": "aws_s3_bucket", "change": {"after": {"tags": {"env": "dev", "owner": "data"}}}},
    {"address": "aws_s3_bucket.tmp", "type": "aws_s3_bucket", "change": {"after": {"tags": {"env": "dev"}}}},
    {"address": "aws_s3_bucket_public_access_block.raw", "type": "aws_s3_bucket_public_access_block", "change": {"after": {"block_public_acls": True}}}]}
required = {"env", "owner"}
problems = [r["address"] for r in plan["resource_changes"] if r["type"] == "aws_s3_bucket" and not required <= set((r["change"]["after"] or {}).get("tags") or {})]
print(problems)
```

**Output:** ['aws_s3_bucket.tmp']. In CI, terraform show -json produces this structure; a small check like this (or OPA, Checkov, tflint rules) fails the pull request when tags are missing.

## Challenges and Lessons

- Bootstrap: the state bucket must exist before Terraform can use it; create it once separately
- Never commit state files or variable files with secrets
- Keep modules small and environments thin
- Plans in CI catch mistakes before they reach production
- Cost: set budgets first, use small sizes, destroy dev environments

## Links

- Modules
- Terraform in CI and Best Practices
- Workspaces and Environments
