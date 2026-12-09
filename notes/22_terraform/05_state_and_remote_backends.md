# State and Remote Backends

## Summary

**State** maps resources in code to real objects in the cloud and stores their attributes. Teams keep it in a **remote backend** (S3, Cloud Storage, Azure Storage, HCP Terraform) with **locking** so two runs cannot change it at once. State often contains secrets, so it must be protected like a database.

## Key Concepts

| Topic | Detail |
|---|---|
| Purpose | Map addresses to real IDs, track metadata and dependencies, speed up plans |
| Local state | terraform.tfstate on disk, fine only for experiments |
| Remote backend | Shared storage with versioning and encryption |
| Locking | Prevents concurrent writes, released after the run |
| Refresh | Plan reads real resources and updates the in-memory state |
| Sensitive data | Passwords and keys can appear in state in plain text |

**Backends**

- S3 backend with native locking (use_lockfile = true, Terraform 1.10 and later). The older DynamoDB table locking is deprecated
- GCS backend with built-in locking
- azurerm backend with blob lease locking
- HCP Terraform or other managed services with locking, history and access control

**State commands**

- terraform state list and state show to inspect
- terraform state mv, rm (prefer moved and removed blocks in code)
- terraform force-unlock only when a lock is stale and nobody is running

## Deep Dive

**What state contains**

State is a JSON document with a version, a serial number incremented on every write, a lineage ID identifying the state's history, outputs, and every resource instance with its attributes, dependencies and provider. Terraform uses it to map addresses to real IDs, to know what to delete when code is removed, to compute differences quickly, and to remember dependencies for correct destroy order. Without state, Terraform could not know that a bucket was created by this configuration.

**Remote backends**

A backend stores state and handles locking. For S3: a versioned, encrypted bucket with public access blocked, and use_lockfile = true, which creates a lock object next to the state using S3 conditional writes; the old DynamoDB locking is deprecated. For GCS: a versioned bucket; locking is built in. Restrict access: only the CI role and a few administrators can read state, because it contains secrets and full infrastructure details. Bucket versioning lets you recover a previous state after a mistake.

**Locking**

Each operation that writes state takes the lock first. If another run holds it, Terraform waits (-lock-timeout) or fails, showing who holds the lock. Crashed runs can leave stale locks; force-unlock with the lock ID only after confirming nobody is running. CI should also serialize applies per state (concurrency groups) to avoid lock contention.

**Splitting state**

One state for an entire organization means slow plans (every resource refreshed), a huge blast radius, and everybody blocked by one lock. Split by environment (dev, prod) and by component with different change rates and owners: organization and IAM foundations, networking, data platform core, each team's datasets and jobs. Pass values between them through outputs published in a parameter store or data source lookups. Rule of thumb: plans should finish in a few minutes and changes should affect only what one team owns.

**State operations**

Inspect with terraform state list and state show. Older imperative commands (state mv, state rm, import) change state directly without review; prefer moved, removed and import blocks in code, which appear in plans and pull requests. terraform state pull and push exist for emergencies; pushing an older serial or different lineage is refused unless forced, for good reason.

**Disaster scenarios**

Lost state: resources still exist, but Terraform thinks it must create everything; recover from bucket versioning or re-import. Corrupted state from concurrent writes: restore the previous version. State showing resources deleted outside Terraform: plan will recreate them; decide whether that is wanted. All three explain why backends need versioning and locking.

**Encryption and secrets**

State encrypted at rest by the backend storage (SSE, CMEK). HCP Terraform encrypts state itself. OpenTofu adds client-side state encryption. Reduce secrets in state with ephemeral values and write-only arguments, and by letting services generate and store their own secrets.

**Serial and lineage protect state**

```python
remote = {"lineage": "7f3a", "serial": 42}

def can_push(local):
    if local["lineage"] != remote["lineage"]:
        return "refused: different lineage"
    if local["serial"] <= remote["serial"]:
        return "refused: older or equal serial"
    return "ok"

print(can_push({"lineage": "7f3a", "serial": 40}), "|", can_push({"lineage": "9b1c", "serial": 50}), "|", can_push({"lineage": "7f3a", "serial": 43}))
```

**Output:** refused: older or equal serial | refused: different lineage | ok. Terraform refuses to overwrite newer state or state from another history.

**Plan time grows with state size**

```sql
CREATE TABLE states AS SELECT * FROM (VALUES ('monolith', 2400), ('network', 150), ('iam', 300), ('data-core', 400), ('team-sales', 120)) AS t(state, resources);
SELECT state, resources, round(resources * 0.25 / 60, 1) AS refresh_minutes FROM states ORDER BY resources DESC LIMIT 2;
```

**Result:** monolith 2400 resources and 10.0 minutes, data-core 400 and 1.7 minutes. An illustrative 0.25 seconds per resource refresh: splitting makes everyday plans fast.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Backend storage | S3 with versioning and encryption | Cloud Storage with versioning |
| Locking | S3 lock file (use_lockfile) | Built into the GCS backend |
| Access control | IAM on the bucket and KMS key | IAM on the bucket, CMEK optional |

## Examples

**HCL: remote backends (not run here)**

```text
terraform {
  backend "s3" {
    bucket       = "acme-terraform-state"
    key          = "data-platform/prod/terraform.tfstate"
    region       = "eu-west-1"
    encrypt      = true
    use_lockfile = true
  }
}

# GCP alternative
# backend "gcs" {
#   bucket = "acme-terraform-state"
#   prefix = "data-platform/prod"
# }
```

**Python: why locking matters**

```python
state = {"serial": 41, "resources": {"bucket"}}
run_a = {**state, "resources": state["resources"] | {"dataset"}}
run_b = {**state, "resources": state["resources"] | {"topic"}}
final_without_lock = run_b
print(sorted(final_without_lock["resources"]), "dataset lost from state")
```

**Output:** ['bucket', 'topic'] dataset lost from state. Two runs without a lock overwrite each other's state, and the dataset becomes unmanaged.

**Python: secrets end up in state**

```python
import json

state = {"resources": [{"type": "random_password", "instances": [{"attributes": {"result": "demo-Pa55-not-real"}}]}]}
text = json.dumps(state)
print("demo-Pa55-not-real" in text)
```

**Output:** True. Generated passwords are stored in state in plain text, so restrict who can read it.

## Common Pitfalls

- State on a laptop or committed to Git
- One state for all environments and teams, so every plan is slow and every mistake is global
- Editing the state file by hand
- Forcing an unlock while another run is active

## Interview Questions

**1. Why does Terraform need state?**

To know which real object each resource is, store attributes and dependencies, and plan changes quickly.

**2. How do you store state for a team?**

A remote backend with versioning, encryption, locking and restricted access, split per environment and component.

**3. What happens if two people apply at once?**

With locking, the second waits or fails. Without it, state can be corrupted or overwritten.

## Interview Answers in Depth

**How do you set up Terraform state for a team on AWS or GCP?**

**Strong answer:** A dedicated, versioned and encrypted bucket in a management account or project, public access blocked, access only for CI roles and admins, S3 native locking or GCS built-in locking, and one state per environment and component with clear keys or prefixes.

**Follow-up: someone deleted the state file. What now?** Restore a previous object version. Without versioning, re-import resources with import blocks.

**Why not one state for everything?**

**Strong answer:** Slow plans, one lock for everybody, and any mistake can touch everything. Split by environment, component and ownership.

**Trap:** splitting so finely that every change needs five coordinated applies.

**Is it safe to give developers read access to state?**

**Strong answer:** Only carefully: state can contain secrets and details of all resources. Share specific outputs instead.

## Links

- Workspaces and Environments
- Encryption and Key Management
