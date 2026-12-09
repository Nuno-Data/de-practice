# Providers and Resources

## Summary

**Providers** are plugins that talk to APIs (AWS, Google Cloud, Azure, Snowflake, Databricks, GitHub). **Resources** are the objects they manage. Terraform builds a dependency graph from references between resources and creates them in the right order, in parallel where possible.

## Key Concepts

| Element | Example |
|---|---|
| required_providers | source = "hashicorp/aws", version = "~> 6.0" |
| provider block | Region, project, default tags or labels |
| resource | resource "aws_s3_bucket" "raw" { ... } |
| Address | aws_s3_bucket.raw |
| Reference | aws_s3_bucket.raw.arn |
| Provider alias | A second configuration, for example another region |

**Dependencies**

- Implicit: referencing an attribute of another resource
- Explicit: depends_on when there is no reference but order matters
- Independent resources are created in parallel (10 at a time by default)

**Lifecycle arguments**

- prevent_destroy: refuse plans that destroy the resource
- create_before_destroy: build the replacement first
- ignore_changes: ignore attributes changed outside Terraform
- replace_triggered_by: replace when another resource changes

**Version constraints**

- ~> 6.0 allows 6.x but not 7.0, = pins exactly, >= sets a minimum
- The lock file records the exact chosen version, terraform init -upgrade changes it

## Deep Dive

**How providers work**

A provider is a separate binary that Terraform starts and talks to over a plugin protocol. It defines resource and data source schemas (arguments, attributes, which force replacement) and implements create, read, update, delete and import against an API. The aws, google and azurerm providers are maintained by HashiCorp and the cloud vendors; others (Snowflake, Databricks, Datadog, GitHub, Kafka) by vendors or the community. Provider quality varies: check maintenance, issues and how they handle eventual consistency.

**Provider configuration**

Configure region, project and defaults in provider blocks in the root module only. Aliases create additional configurations: provider "aws" { alias = "us" region = "us-east-1" } and resource arguments provider = aws.us. Modules receive providers from callers through the providers argument. default_tags (AWS) and default_labels (Google) apply metadata to every resource, a simple way to enforce cost and ownership tags.

**Resources, addresses and identity**

Each resource has a type and local name, giving an address like aws_s3_bucket.raw, or with for_each aws_s3_bucket.this["raw"], or in modules module.lake.aws_s3_bucket.this["raw"]. State maps the address to the real ID. Renaming the address in code without a moved block looks like delete plus create to Terraform. Resource attributes include arguments you set and attributes computed by the provider (ARN, self_link, IDs).

**Dependencies in practice**

References create edges in the graph. A role attachment referencing a role and a policy waits for both. Use depends_on only for hidden dependencies, for example an API that must be enabled (google_project_service) before creating resources, or an IAM binding that must exist before a job runs. Overusing depends_on makes data sources wait until apply and plans less informative.

**Eventual consistency**

Cloud APIs are often eventually consistent: a new service account may not be usable in an IAM binding for some seconds. Good providers retry; otherwise apply fails and succeeds on rerun. Knowing this explains "flaky" applies.

**Lifecycle in detail**

prevent_destroy makes any plan that would destroy the resource fail, a guard for buckets, datasets and databases; remove it deliberately in a reviewed change when deletion is intended. Many resources also have their own deletion protection (deletion_protection on Cloud SQL and BigQuery tables, termination protection), which protects against deletion by other tools too. create_before_destroy avoids downtime on replacement but needs unique names. ignore_changes is right for attributes that another system manages (autoscaled node counts, labels added by a platform), wrong as a way to hide drift.

**Data platform providers**

Snowflake: databases, warehouses with sizes and auto-suspend, roles, grants, users, network policies. Databricks: workspaces (via cloud providers), clusters policies, jobs, Unity Catalog metastores, catalogs, schemas and grants. Kafka providers: topics with partitions and retention. Managing grants as code gives reviewable, auditable access control for the warehouse.

**Ordering with a hidden dependency**

```python
from graphlib import TopologicalSorter

refs = {"dataset": set(), "job": {"dataset"}}
hidden = {"dataset": {"bigquery_api_enabled"}, "bigquery_api_enabled": set()}
without = list(TopologicalSorter(refs).static_order())
with_dep = list(TopologicalSorter({**refs, **hidden}).static_order())
print(without[0], "|", with_dep[0])
```

**Output:** dataset | bigquery_api_enabled. Without depends_on, Terraform could create the dataset before the API is enabled and fail.

**prevent_destroy as a plan guard**

```python
protected = {"google_bigquery_dataset.marts", "google_storage_bucket.raw"}
plan = [("google_bigquery_dataset.marts", "replace"), ("google_storage_bucket.tmp", "delete")]
errors = [a for a, act in plan if act in ("delete", "replace") and a in protected]
print(f"Error: Instance cannot be destroyed: {errors[0]}" if errors else "plan ok")
```

**Output:** Error: Instance cannot be destroyed: google_bigquery_dataset.marts. The whole plan fails, so nothing is applied.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Provider | hashicorp/aws | hashicorp/google, hashicorp/google-beta |
| Default metadata | default_tags in the provider | default_labels in the provider |
| Data platform providers | Snowflake, Databricks (on AWS) | Snowflake, Databricks (on GCP) |

## Examples

**HCL: providers and dependent resources (not run here)**

```text
terraform {
  required_version = ">= 1.10"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.0" }
  }
}

provider "aws" {
  region = "eu-west-1"
  default_tags { tags = { team = "data", managed_by = "terraform" } }
}

resource "aws_s3_bucket" "raw" {
  bucket = "acme-lake-raw-prod"
  lifecycle { prevent_destroy = true }
}

resource "aws_s3_bucket_versioning" "raw" {
  bucket = aws_s3_bucket.raw.id
  versioning_configuration { status = "Enabled" }
}
```

**Python: dependency graph decides the order**

```python
from graphlib import TopologicalSorter

deps = {"bucket_versioning": {"bucket"}, "bucket": set(), "iam_policy": {"bucket"}, "role_attachment": {"iam_policy", "role"}, "role": set()}
ts = TopologicalSorter(deps)
ts.prepare()
waves = []
while ts.is_active():
    ready = sorted(ts.get_ready())
    waves.append(ready)
    ts.done(*ready)
print(waves)
```

**Output:** [['bucket', 'role'], ['bucket_versioning', 'iam_policy'], ['role_attachment']]. Each wave runs in parallel.

**Python: version constraint ~> 6.0**

```python
from packaging.version import Version

def pessimistic(v, base="6.0"):
    b = Version(base)
    return b <= Version(v) < Version(f"{b.major + 1}.0")

print([v for v in ["5.99.0", "6.0.0", "6.12.1", "7.0.0"] if pessimistic(v)])
```

**Output:** ['6.0.0', '6.12.1']

## Common Pitfalls

- No version constraints, so a new major provider breaks plans
- depends_on everywhere, which slows plans and hides real dependencies
- Changing an argument that forces replacement of a database or bucket
- ignore_changes used to hide drift that should be fixed

## Interview Questions

**1. What is a provider?**

A plugin that translates Terraform resources into API calls for a platform.

**2. How does Terraform know the creation order?**

From references between resources, which build a dependency graph, plus explicit depends_on.

**3. How do you protect a production bucket from deletion?**

lifecycle prevent_destroy, deletion protection on the resource where available, and plan checks in CI.

## Interview Answers in Depth

**How do you manage resources in two regions or two accounts in one configuration?**

**Strong answer:** Provider aliases, one configuration per region or account role, and pass the right one to resources or modules with the provider or providers argument. For strong separation, separate root configurations per account are often cleaner.

**Follow-up: where do provider blocks belong?** In root modules only; reusable modules declare required providers and receive configurations.

**A plan wants to replace a production dataset. What do you do?**

**Strong answer:** Stop and find which argument forces replacement. Usually revert that change or migrate data with a new resource next to the old. prevent_destroy and deletion protection should already block it.

**Trap:** approving because the plan says it will be recreated identically: the data is not recreated.

**When do you use depends_on?**

**Strong answer:** Only for dependencies Terraform cannot see from references, such as enabling an API first.

## Links

- S3
- Variables, Locals and Outputs
