# Workspaces and Environments

## Summary

There are two common ways to manage dev, test and prod: **CLI workspaces** (one configuration, several states) and **separate directories or state files per environment** that call the same modules. Most teams prefer separate directories or separate backends for production, because they isolate credentials and make the environment explicit.

## Key Concepts

| Approach | How | Good for | Risk |
|---|---|---|---|
| CLI workspaces | terraform workspace select prod, state per workspace | Identical short-lived copies, feature environments | Easy to apply to the wrong workspace, same credentials |
| Directory per environment | envs/dev, envs/prod calling shared modules | Long-lived environments with differences | Some duplication of wiring |
| Separate accounts or projects | Each environment in its own cloud account | Strong isolation | More setup |
| Managed workspaces (HCP Terraform) | A workspace per environment with own variables and permissions | Teams using HCP Terraform | Different meaning from CLI workspaces |

- terraform.workspace returns the current CLI workspace name
- S3 backend stores non-default workspaces under the env:/ prefix by default, GCS as prefix/workspace.tfstate
- Also split state by component (network, data platform, IAM), not only by environment

## Deep Dive

**Two meanings of workspace**

In the Terraform CLI, a workspace is just a named state for the same configuration and backend: terraform workspace new feature-123 creates an empty state; terraform.workspace returns the name. In HCP Terraform, a workspace is a full unit with its own configuration source, variables, state, permissions and run history, closer to "a root configuration per environment". Interviewers may mean either; clarify.

**Why many teams avoid CLI workspaces for prod**

All workspaces share one backend configuration, so the same credentials can usually reach all states. The only difference between applying to dev and to prod is a selected workspace name, easy to get wrong in a terminal. Differences between environments become conditionals on terraform.workspace spread through code. HashiCorp's documentation itself says CLI workspaces are not suited for strong separation of environments with different credentials and access.

**Directory per environment**

A common layout: modules/ with reusable modules, envs/dev, envs/test, envs/prod each with main.tf calling modules, a backend configuration with its own key, and a tfvars file. Differences are explicit values, not conditionals. CI runs plan and apply per directory with environment-specific credentials, and production requires approval. Duplication is limited to wiring, which tools like Terragrunt (DRY backend and input configuration) or Terramate can reduce further.

**Account and project boundaries**

The strongest isolation is one cloud account (AWS) or project (GCP) per environment, created by a foundation configuration (AWS Organizations with Control Tower or Account Factory, GCP folders with project factories). Each environment's Terraform role can only act in its own account. A mistake in dev cannot touch prod, by design.

**Good uses of CLI workspaces**

Temporary copies of an identical stack: a test environment per pull request, a load-test copy, or a training environment per participant. The configuration stays the same and only names differ (include terraform.workspace in names to avoid collisions). Destroy them automatically after use.

**Promotion between environments**

Changes to modules flow dev, then test, then prod: the same module version is applied to each in turn, with plans reviewed at each stage. Pin module versions per environment so prod upgrades only after dev and test succeed. This mirrors code promotion in CI-CD.

**Environment parity for data**

Same modules everywhere, with sizes varying: BigQuery reservations or Snowflake warehouse sizes, node counts, retention periods. Keep dangerous differences small: if prod has CMEK encryption and private networking but dev does not, problems with them appear first in prod. Use smaller but structurally identical setups.

**Choosing state keys per environment and component**

```python
def key(env, component):
    assert env in {"dev", "test", "prod"}, "unknown environment"
    return f"{component}/{env}/terraform.tfstate"

print([key(e, "data-platform") for e in ("dev", "prod")])
```

**Output:** ['data-platform/dev/terraform.tfstate', 'data-platform/prod/terraform.tfstate']. Separate keys, and in practice separate buckets or accounts for prod.

**Workspace names must reach resource names**

```python
workspaces = ["default", "pr-412", "pr-415"]
names = [f"acme-lake-raw-{ws}" for ws in workspaces]
print(len(names) == len(set(names)), names[1])
```

**Output:** True acme-lake-raw-pr-412. Including the workspace in globally unique names avoids collisions between parallel copies.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Isolation per environment | Accounts in AWS Organizations | Projects in folders |
| Credentials per environment | Separate roles per account | Separate service accounts per project |

## Examples

**HCL: directory per environment (not run here)**

```text
# envs/prod/main.tf
module "platform" {
  source       = "../../modules/data-platform"
  env          = "prod"
  project_id   = "acme-data-prod"
  bq_location  = "EU"
  alert_emails = ["data-oncall@example.com"]
}

# envs/dev/main.tf uses the same module with env = "dev" and smaller settings
```

**Python: state paths per workspace**

```python
def s3_key(workspace, key="data-platform/terraform.tfstate", prefix="env:"):
    return key if workspace == "default" else f"{prefix}/{workspace}/{key}"

print(s3_key("default"), s3_key("feature-123"), sep="\n")
```

**Output:** data-platform/terraform.tfstate, then env:/feature-123/data-platform/terraform.tfstate

**Python: settings from the workspace name**

```python
sizes = {"dev": {"slots": 100, "nodes": 1}, "prod": {"slots": 2000, "nodes": 5}}
workspace = "feature-123"
print(sizes.get(workspace, sizes["dev"]))
```

**Output:** {'slots': 100, 'nodes': 1}. Feature workspaces fall back to dev sizing.

## Common Pitfalls

- Applying in the wrong CLI workspace
- Using workspaces for prod and dev with the same credentials
- One state for everything, so a network change and a dataset change wait for each other
- Copy-pasted environment folders that drift apart

## Interview Questions

**1. How do you manage several environments with Terraform?**

Shared modules, a small root configuration per environment with its own backend and credentials, preferably in separate accounts or projects.

**2. What are CLI workspaces good for?**

Several identical copies of one configuration, such as temporary test environments.

**3. Why split state by component?**

Smaller blast radius, faster plans, and teams can change their parts independently.

## Interview Answers in Depth

**Workspaces or directories for dev and prod?**

**Strong answer:** Directories (or separate HCP Terraform workspaces) per environment calling shared modules, each with its own backend and credentials, ideally in separate accounts or projects. CLI workspaces I use for temporary identical copies such as test environments per pull request.

**Follow-up: how do you avoid duplication?** Logic lives in modules; environment folders only wire modules and set values. Terragrunt can remove repeated backend configuration.

**How do you promote an infrastructure change to production?**

**Strong answer:** Release a module version, apply it in dev and test with reviewed plans, then bump the version in prod with an approved plan in CI.

**Trap:** testing in dev with different modules than prod uses.

**How do you prevent applying to the wrong environment?**

**Strong answer:** Separate credentials per environment, CI-only applies for prod, and protected environments with approval.

## Links

- Environments: Dev, Test, Prod
- State and Remote Backends
