# Infrastructure as Code Basics

## Summary

Infrastructure as code (IaC) means **defining servers, networks, buckets, databases and permissions in versioned files** instead of clicking in consoles. Tools compare the files with reality and make the changes. The result is reviewable, repeatable and recoverable infrastructure.

## Key Concepts

| Idea | Meaning |
|---|---|
| Declarative | Describe the desired end state, the tool works out the steps |
| Imperative | Write the steps yourself (scripts, CLI calls) |
| Idempotent | Applying the same code twice changes nothing the second time |
| Drift | Reality differs from code because of manual changes |
| Immutable infrastructure | Replace resources instead of changing them in place |
| GitOps | Git is the source of truth, changes go through pull requests |

**Why data engineers care**

- Buckets, datasets, warehouses, IAM roles, service accounts, networks and schedulers are infrastructure
- Every environment created from the same code, so dev matches prod
- Permissions reviewed in pull requests and auditable in Git history
- A lost region or account can be rebuilt

**Tools**

- Terraform (HashiCorp, Business Source License since 1.6) and OpenTofu (open-source fork, Linux Foundation)
- Cloud-specific: CloudFormation and CDK on AWS, Infrastructure Manager (runs Terraform) on GCP, Bicep on Azure
- Pulumi: infrastructure in general-purpose languages

## Deep Dive

**Why clicking in a console does not scale**

A data platform has hundreds of objects: buckets per zone and environment, datasets, warehouses, service accounts, IAM bindings, networks, schedulers, secrets, alert policies. Created by hand, nobody knows exactly how production is configured, dev never quite matches prod, permissions accumulate silently, and rebuilding after an incident takes weeks of archaeology. Infrastructure as code makes the files the documentation, the change process and the recovery plan at once.

**The benefits interviewers expect**

Review: a pull request shows that a service account gets BigQuery Admin, and someone can say no. Repeatability: the same module creates dev, test and prod. Auditability: Git history answers who changed a permission, when and why. Recovery: a new region or account can be created from code. Speed: new teams or projects get a standard setup in minutes. Consistency: security settings (encryption, public access blocks, labels) are defaults in modules, not checklists.

**Declarative tools and the reconciliation idea**

Terraform, CloudFormation, Bicep and Kubernetes manifests are declarative: you describe what should exist. The tool reads current reality, computes a difference, and executes the needed create, update and delete calls in dependency order. The same idea as Kubernetes controllers, but Terraform runs on demand (plan and apply), not continuously. Imperative scripts (CLI calls in bash) must handle every case themselves: does it exist already, was it changed, in which order; they rarely stay idempotent.

**Mutable and immutable approaches**

Mutable: change servers in place (configuration management tools such as Ansible). Immutable: replace with a new version built from an image. Data platforms are mostly managed services, so the question becomes which changes are in place and which force replacement. A provider marks arguments that cannot be changed: changing the location of a dataset or the name of a bucket means destroy and recreate, which deletes the data. Knowing this is what separates people who have run Terraform in production.

**Terraform, OpenTofu and alternatives**

HashiCorp changed Terraform's license from MPL to the Business Source License in version 1.6 (2023). The community forked the last open version as OpenTofu, now under the Linux Foundation, compatible for most configurations and adding features of its own such as state encryption. IBM completed its acquisition of HashiCorp in 2025. In interviews, knowing both exist and that the language is nearly identical is enough. Pulumi and CDK let you write infrastructure in Python or TypeScript, useful when logic is complex, at the cost of less uniform code. CloudFormation and Bicep are native to one cloud, with deep integration but no multi-cloud.

**What belongs in IaC for data teams**

Storage and compute: buckets, lifecycle rules, datasets, warehouses, clusters, Kafka topics. Identity: service accounts, roles, bindings, workload identity. Networking: VPCs, private endpoints, firewall rules. Orchestration infrastructure: Composer or MWAA environments, schedulers. Observability: alert policies, dashboards, log sinks. Data platform objects through providers: Snowflake databases, roles and grants, Databricks workspaces, clusters policies and Unity Catalog grants. What usually does not: table schemas and transformations (dbt or migrations), data itself, and objects created dynamically by pipelines.

**Organizational practice**

The rule that makes IaC work: the console is read-only for humans in production. Changes go through code. Emergencies use a break-glass role, and the change is written back to code afterwards. Without this rule, drift returns within weeks.

**A plan as a difference of maps**

```python
code = {"bucket.raw": {"versioning": True, "location": "EU"}, "bucket.curated": {"versioning": True, "location": "EU"}}
real = {"bucket.raw": {"versioning": False, "location": "EU"}, "bucket.old": {"versioning": False, "location": "US"}}
plan = {}
for addr in code.keys() | real.keys():
    if addr not in real:
        plan[addr] = "create"
    elif addr not in code:
        plan[addr] = "delete"
    elif code[addr] != real[addr]:
        plan[addr] = "update"
print(dict(sorted(plan.items())))
```

**Output:** {'bucket.curated': 'create', 'bucket.old': 'delete', 'bucket.raw': 'update'}

**Force-new arguments decide update or replace**

```python
force_new = {"google_storage_bucket": {"name", "location"}, "google_bigquery_dataset": {"dataset_id", "location"}}

def action(rtype, changed):
    return "replace" if changed & force_new[rtype] else "update in place"

print(action("google_storage_bucket", {"labels"}), "|", action("google_bigquery_dataset", {"location"}))
```

**Output:** update in place | replace. Changing a dataset location means destroying it and its tables.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Native IaC | CloudFormation, CDK | Infrastructure Manager (Terraform), Config Connector |
| Terraform provider | hashicorp/aws | hashicorp/google |
| Policy checks | AWS Config rules | Organization policies |

## Examples

**Python: declarative means desired state, not steps**

```python
desired = {"bucket:raw", "bucket:curated", "dataset:analytics"}
actual = {"bucket:raw", "bucket:tmp-old"}
print("create", sorted(desired - actual))
print("delete", sorted(actual - desired))
```

**Output:** create ['bucket:curated', 'dataset:analytics'], then delete ['bucket:tmp-old']. The tool computes the steps from the difference.

**Python: idempotency**

```python
def apply(desired, actual):
    return set(desired), len(set(desired) ^ set(actual))

state, changes1 = apply({"a", "b"}, {"a"})
state, changes2 = apply({"a", "b"}, state)
print(changes1, changes2)
```

**Output:** 1 0. The second apply finds nothing to change.

**HCL: a bucket as code (not run here)**

```text
resource "google_storage_bucket" "raw" {
  name                        = "acme-lake-raw-prod"
  location                    = "EU"
  uniform_bucket_level_access = true
  labels                      = { team = "data", env = "prod" }
}
```

## Common Pitfalls

- Mixing console changes and code, so code no longer describes reality
- One huge configuration for everything, slow and risky to change
- Secrets written into code files
- Treating IaC as a one-time migration instead of the only way to change infrastructure

## Interview Questions

**1. What is infrastructure as code?**

Defining infrastructure in versioned files that a tool applies, so changes are reviewed, repeatable and auditable.

**2. Declarative or imperative?**

Declarative describes the end state, imperative the steps. Terraform is declarative.

**3. What is drift?**

A difference between the code and real infrastructure, usually from manual changes.

## Interview Answers in Depth

**Why should a data team use infrastructure as code?**

**Strong answer:** Our platform is mostly infrastructure: buckets, datasets, IAM, networks, schedulers. With code, every change is reviewed, environments are identical, history shows who granted which access, and we can rebuild after an incident. Security defaults live in modules, so they cannot be forgotten.

**Follow-up: what would you not put in Terraform?** Table schemas and transformations, which belong to dbt or migrations, and objects created dynamically by pipelines.

**Someone fixed production in the console during an incident. What now?**

**Strong answer:** That is fine with a break-glass process, but the change must go back into code immediately, otherwise the next apply reverts it or drift hides it. Then review why the code path was too slow.

**Trap:** saying manual changes are forbidden without an emergency path.

**Terraform or OpenTofu?**

**Strong answer:** Nearly the same language and workflow. The choice depends on licensing policy and features; I can work with either.

## Links

- Installation and Core Workflow
- DevOps and DataOps Principles
