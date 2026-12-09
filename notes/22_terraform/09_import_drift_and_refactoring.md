# Import, Drift and Refactoring

## Summary

Real infrastructure changes outside code, and code needs restructuring over time. Terraform handles this with **import blocks** (adopt existing resources), **refresh-only plans** (see drift), **moved blocks** (rename without destroying) and **removed blocks** (stop managing without deleting).

## Key Concepts

| Situation | Tool |
|---|---|
| Existing resource created by hand | import block, plan -generate-config-out |
| Something changed outside Terraform | plan shows the difference, plan -refresh-only to accept it into state |
| Rename or move into a module | moved block (from, to) |
| Stop managing but keep the resource | removed block with lifecycle destroy = false |
| Force recreation | apply -replace=ADDRESS |
| Old commands | terraform import, state mv, state rm (work, but are not reviewed in code) |

**Drift handling options**

- Revert reality to code by applying
- Accept the change by updating code
- Investigate who changed it and why, then prevent it with permissions

**Refactoring safely**

- Read every plan after a refactor: it should show moves, not destroys and creates
- Keep moved blocks until all states have applied them

## Deep Dive

**Adopting existing infrastructure**

Most companies start with infrastructure built by hand. Import blocks (Terraform 1.5) declare to = address and id = cloud ID in code; plan shows the import, and apply records it in state. With terraform plan -generate-config-out=generated.tf, Terraform writes a starting configuration for imported resources, which you then clean up (remove computed attributes, use variables and references). The goal is a plan with no changes after import: then code and reality agree. Import in small batches, starting with low-risk resources. Import blocks also support for_each, useful for many similar resources.

**Understanding drift**

Drift arises from console changes, other tools, automatic changes by the cloud (default labels, provider-side defaults) and processes like autoscaling. A normal plan shows drift as changes Terraform will revert. terraform plan -refresh-only shows only differences between state and reality, and apply -refresh-only accepts them into state without changing resources. Decide case by case: revert (code is right), adopt (update code to match), or ignore_changes when another system legitimately owns the attribute.

**Detecting drift continuously**

Run scheduled plans (nightly) in CI for each state with -detailed-exitcode: exit code 2 means changes are present, which triggers an alert or opens an issue. HCP Terraform and some platforms provide drift detection built in. Combine with cloud audit logs to find who changed what, and with permissions that make manual production changes rare.

**Refactoring with moved blocks**

Renaming resources, moving them into modules, switching from count to for_each, or splitting modules changes addresses. moved { from = ... to = ... } tells Terraform these are the same objects; plan shows moves instead of destroy and create. For count to for_each, write one moved block per instance: from aws_s3_bucket.this[0] to aws_s3_bucket.this["raw"]. Keep moved blocks in the code until all states using it, including other teams' configurations using your module, have applied them.

**Removing from management**

removed { from = address lifecycle { destroy = false } } (Terraform 1.7) removes a resource from state without deleting it, reviewed in a pull request, replacing terraform state rm. Use it when handing a resource over to another configuration or team; the receiving side imports it.

**Moving resources between states**

When splitting a monolithic state, combine removed in the old configuration with import in the new one, applied in the right order: first import into the new state (now both manage it briefly, so make no changes), then remove from the old. Verify with plans showing no changes on both sides.

**Forcing replacement**

terraform apply -replace=address recreates a damaged resource (a corrupted VM, a node pool stuck in a bad state). It replaced the older taint command and shows the replacement in the plan before acting.

**Big refactors**

Treat them like database migrations: small steps, each with a plan reviewed for zero destroys of stateful resources, prevent_destroy on critical resources as a safety net, and backups or snapshots before risky changes.

**count to for_each needs moved blocks**

```python
old = ["raw", "curated", "marts"]
moved = [f'moved {{ from = aws_s3_bucket.this[{i}] to = aws_s3_bucket.this["{name}"] }}' for i, name in enumerate(old)]
print(moved[0])
print(len(moved), "moves, 0 destroys")
```

**Output:** moved { from = aws_s3_bucket.this[0] to = aws_s3_bucket.this["raw"] }, then 3 moves, 0 destroys.

**Detailed exit codes for a drift job**

```python
def drift_status(exit_code):
    return {0: "no changes", 1: "error", 2: "drift or pending changes: alert"}[exit_code]

print([drift_status(c) for c in (0, 2, 1)])
```

**Output:** ['no changes', 'drift or pending changes: alert', 'error']. terraform plan -detailed-exitcode in a nightly job.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Detect drift outside Terraform | CloudFormation drift detection, AWS Config | Cloud Asset Inventory, Infrastructure Manager drift |
| Bulk export to Terraform | (third-party tools) | gcloud resource-config bulk-export |

## Examples

**HCL: import, moved and removed blocks (not run here)**

```text
import {
  to = google_storage_bucket.legacy_raw
  id = "acme-legacy-raw"
}

moved {
  from = google_bigquery_dataset.analytics
  to   = module.warehouse.google_bigquery_dataset.analytics
}

removed {
  from = google_storage_bucket.old_exports
  lifecycle {
    destroy = false
  }
}
```

**Python: rename without a moved block**

```python
state = {"google_bigquery_dataset.analytics": "projects/p/datasets/analytics"}
code = {"module.warehouse.google_bigquery_dataset.analytics"}
plan = [("destroy", a) for a in state if a not in code] + [("create", a) for a in code if a not in state]
print(plan)
```

**Output:** a destroy of the old address and a create of the new one. Without a moved block a simple rename would delete and recreate the dataset with all its tables.

**SQL: drift report**

```sql
CREATE TABLE code AS SELECT * FROM (VALUES ('bucket.raw', 'versioning', 'true'), ('bucket.raw', 'public_access', 'blocked'), ('dataset.marts', 'location', 'EU')) AS t(address, attr, value);
CREATE TABLE real AS SELECT * FROM (VALUES ('bucket.raw', 'versioning', 'true'), ('bucket.raw', 'public_access', 'allowed'), ('dataset.marts', 'location', 'EU')) AS t(address, attr, value);
SELECT c.address, c.attr, c.value AS in_code, r.value AS in_cloud FROM code c JOIN real r USING (address, attr) WHERE c.value <> r.value;
```

**Result:** bucket.raw, public_access, blocked in code, allowed in the cloud. Someone opened a bucket manually: revert it and find out why.

## Common Pitfalls

- Renaming resources without moved blocks, causing destroy and create
- terraform state rm followed by forgetting the resource exists
- Fixing drift by ignore_changes instead of finding the cause
- Importing without matching configuration, so the next plan changes the resource

## Interview Questions

**1. How do you bring existing resources under Terraform?**

import blocks with matching configuration (or generated configuration), then a plan that shows no changes.

**2. How do you rename a resource safely?**

A moved block, and check that the plan shows a move with no destroy.

**3. How do you detect drift?**

Scheduled plans or refresh-only plans in CI that alert when changes appear.

## Interview Answers in Depth

**How would you bring a manually built data platform under Terraform?**

**Strong answer:** Inventory resources, then import them in small batches with import blocks and generated configuration, refactor the generated code into modules with variables, and aim for plans with zero changes. Lock down console write access in production, and add nightly drift detection.

**Follow-up: what if the plan after import still shows changes?** Adjust code to match reality unless the difference is a deliberate fix, and apply only intended changes.

**How do you move resources into a module without recreating them?**

**Strong answer:** moved blocks from the old address to the module address, then check that the plan shows only moves.

**Trap:** using terraform state mv on a laptop with no review.

**How do you hand a resource to another team's configuration?**

**Strong answer:** Import it in their configuration, then a removed block with destroy = false in ours, verifying both plans.

## Links

- Modules
- Terraform in CI and Best Practices
