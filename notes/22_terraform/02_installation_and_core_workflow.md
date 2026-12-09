# Installation and Core Workflow

## Summary

The Terraform workflow is **write, init, plan, apply**. init downloads providers and configures the backend, plan shows what will change, apply makes the changes and records them in state. Always read the plan before applying.

## Key Concepts

| Command | What it does |
|---|---|
| terraform init | Downloads providers and modules, configures the backend, writes the lock file |
| terraform fmt | Formats code |
| terraform validate | Checks syntax and internal consistency |
| terraform plan | Compares code, state and reality, shows the changes |
| terraform apply | Executes a plan |
| terraform destroy | Deletes everything in the configuration |
| terraform output | Shows output values |
| terraform show | Shows state or a saved plan |

**Plan symbols**

- + create, - destroy, ~ update in place, -/+ destroy and recreate (replace)
- "known after apply" means the value is computed by the provider
- Save a plan with -out=tfplan and apply exactly that file

**Files**

- *.tf files in a directory form one configuration (root module)
- .terraform/ holds downloaded providers, do not commit it
- .terraform.lock.hcl pins provider versions and hashes, commit it
- terraform.tfstate holds state when no remote backend is set, never commit it

**Installation**

- Install a pinned version with a package manager or a version manager (tfenv, mise), and require it in code with required_version

## Deep Dive

**What happens during init**

terraform init reads the terraform block. It configures the backend and, if state exists remotely, connects to it. It resolves provider requirements against the registry, downloads the provider binaries for your platform into .terraform/providers, and writes .terraform.lock.hcl with the selected versions and their checksums. It downloads modules into .terraform/modules. Rerun init after changing providers, modules or backend. In CI, use a provider cache (TF_PLUGIN_CACHE_DIR) to avoid downloading on every run.

**The lock file**

The lock file pins exact provider versions and hashes, so every machine uses the same provider build. Commit it. When CI runs on Linux and developers on Windows or macOS, record hashes for all platforms with terraform providers lock -platform=linux_amd64 -platform=darwin_arm64 -platform=windows_amd64, or CI will fail verifying checksums. Upgrade deliberately with terraform init -upgrade in a pull request.

**What happens during plan**

Terraform loads configuration and state, refreshes by reading every managed resource from the provider APIs, evaluates expressions, builds the graph, and compares desired with current values for each resource. Providers decide whether a change is an update or requires replacement. The output lists actions and attribute differences. Values unknown until apply (an ID of a resource not yet created) show as known after apply. Large configurations make refresh slow; -refresh=false skips it for quick checks, never for real applies.

**Saved plans**

plan -out=tfplan writes a binary plan containing the exact actions and the state version. apply tfplan executes exactly that and fails if state changed in between, so the reviewed plan is the applied plan. terraform show -json tfplan produces machine-readable output for policy checks and pull request comments. Saved plans can contain sensitive values, so treat them as secrets in CI artifacts.

**What happens during apply**

Terraform walks the graph, calling create, update and delete operations in parallel up to -parallelism (10). After each operation it writes new state. If something fails halfway, completed changes stay applied and recorded; fix and apply again. Terraform does not roll back automatically, which matters when planning risky changes.

**Formatting and validation**

terraform fmt rewrites files to the canonical style; fmt -check in CI fails on unformatted code. validate checks syntax, references and types without contacting APIs. tflint adds provider-aware rules (invalid instance types, deprecated arguments, naming conventions).

**Version management**

Pin Terraform in code with required_version and install the same version in CI and locally (tfenv, mise, asdf or setup-terraform in GitHub Actions). State written by a newer version may not be readable by older ones, so a developer upgrading locally can block CI. Upgrade on purpose, in all places together.

**Authentication**

Terraform uses the provider's normal credential chain: AWS profiles, SSO sessions and roles; Google application default credentials or service account impersonation (impersonate_service_account in the provider); Azure CLI or managed identity. Never put access keys in provider blocks. Developers plan with read-only roles; applies to production happen in CI.

**Failure halfway: no automatic rollback**

```python
steps = ["create network", "create subnet", "create database", "create user"]
applied = []
for s in steps:
    if s == "create database":
        print("error:", s, "| applied and kept in state:", applied)
        break
    applied.append(s)
```

**Output:** error: create database | applied and kept in state: ['create network', 'create subnet']. A rerun continues from there; nothing is undone automatically.

**Lock file hashes per platform**

```python
lock = {"registry.terraform.io/hashicorp/google": {"version": "7.5.0", "platforms": {"windows_amd64"}}}
ci_platform = "linux_amd64"
ok = ci_platform in lock["registry.terraform.io/hashicorp/google"]["platforms"]
print("checksum ok" if ok else "init fails: run terraform providers lock for linux_amd64")
```

**Output:** init fails: run terraform providers lock for linux_amd64. Illustrative version number; the point is the missing platform hash.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Authentication for Terraform | AWS CLI profiles, SSO, roles | gcloud application-default credentials, service account impersonation |
| Managed Terraform runs | (third party, HCP Terraform) | Infrastructure Manager |

## Examples

**Python: reading a plan summary**

```python
actions = ["create", "create", "update", "replace", "delete"]
from collections import Counter
c = Counter(actions)
print(f"Plan: {c['create'] + c['replace']} to add, {c['update']} to change, {c['delete'] + c['replace']} to destroy.")
```

**Output:** Plan: 3 to add, 1 to change, 2 to destroy. A replace counts as both an add and a destroy, so read it carefully.

**Python: refuse risky plans automatically**

```python
plan = [{"address": "google_bigquery_dataset.analytics", "action": "replace"}, {"address": "google_storage_bucket.tmp", "action": "update"}]
protected = ("google_bigquery_dataset", "google_sql_database_instance", "aws_s3_bucket")
risky = [p["address"] for p in plan if p["action"] in ("delete", "replace") and p["address"].startswith(protected)]
print(risky or "ok")
```

**Output:** ['google_bigquery_dataset.analytics']. Replacing a dataset deletes its tables, so CI should stop and ask for review.

**Shell: the core loop (not run here)**

```text
terraform init
terraform fmt -check -recursive
terraform validate
terraform plan -out=tfplan
terraform show -json tfplan > plan.json
terraform apply tfplan
```

## Common Pitfalls

- Running apply without reading the plan
- Applying from a laptop with different versions than CI
- Committing .terraform or state files
- Ignoring "must be replaced" in a plan for a stateful resource

## Interview Questions

**1. What does terraform init do?**

Configures the backend, downloads providers and modules, and writes the dependency lock file.

**2. What is the difference between plan and apply?**

plan shows the changes, apply executes them. In CI, apply a saved plan so what was reviewed is what runs.

**3. What does -/+ mean in a plan?**

The resource will be destroyed and recreated, usually because an argument cannot be changed in place.

## Interview Answers in Depth

**Walk me through what happens when you run terraform plan.**

**Strong answer:** Terraform loads code and state, refreshes each resource from the APIs, evaluates expressions, builds a dependency graph, and asks providers to compare desired and current values. It prints creates, updates, replaces and deletes, with values unknown until apply marked as such. Nothing changes in the cloud.

**Follow-up: and if apply fails halfway?** Completed changes remain and are in state. Fix the cause and apply again; there is no automatic rollback.

**Why commit .terraform.lock.hcl?**

**Strong answer:** It pins exact provider versions and checksums, so everyone and CI use the same build. Without it, a new provider release can change behavior silently.

**Trap:** adding the lock file to .gitignore.

**Why apply a saved plan in CI?**

**Strong answer:** So exactly what reviewers approved is executed. A fresh plan could include changes nobody saw.

## Links

- State and Remote Backends
- Terraform in CI and Best Practices
