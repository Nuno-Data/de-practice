# Modules

## Summary

A **module** is a directory of Terraform files used as a reusable component with inputs (variables) and outputs. Good modules encode standards once, for example "a data lake bucket with encryption, versioning, lifecycle and labels", so every team gets the same secure setup.

## Key Concepts

| Term | Meaning |
|---|---|
| Root module | The directory where you run terraform |
| Child module | Called with a module block |
| Source | Local path, Git URL, Terraform Registry, private registry |
| Version | Pinned with version (registry) or ref (Git) |
| Inputs and outputs | Variables in, outputs out, nothing else is visible |

**Design guidelines**

- One purpose per module, with clear inputs and sensible secure defaults
- Expose outputs other modules need (IDs, names, ARNs)
- Avoid deep nesting of modules
- Version modules and change major versions for breaking changes
- Document with a README and examples, test with terraform test

**When not to make a module**

- A thin wrapper around a single resource adds little
- Premature abstraction makes changes harder

## Deep Dive

**What a module really is**

Every directory with .tf files is a module. The root module is where you run Terraform; child modules are called with module blocks. A module has its own namespace: callers see only its outputs, and the module sees only its variables. This encapsulation is what makes modules reusable and safe to change internally.

**Module sources and versions**

Local paths (../modules/lake) for modules in the same repository. Git URLs with ?ref=v2.3.0 for a separate modules repository, ideally pinned to a tag or commit. The public Terraform Registry (terraform-aws-modules, terraform-google-modules) with version constraints. Private registries (HCP Terraform, Artifactory, GitLab) for organization modules. Pin versions everywhere; upgrade through pull requests, and use automated update tools for visibility.

**Good module design**

A module represents a meaningful unit: a lake bucket with encryption, versioning, lifecycle and IAM; a BigQuery dataset with access groups and default table expiration; a service account with workload identity for a pipeline; a complete Composer environment. Inputs are what callers must decide; secure defaults cover the rest. Do not configure providers inside reusable modules. Keep nesting shallow (root calls a few composite modules, which call a few resource modules). Avoid passing huge objects through many layers.

**Composition**

Root configurations compose modules: outputs of one feed inputs of another (module.network.subnet_id to module.composer). This is clearer than modules calling modules deep inside. Platform teams provide modules; product teams compose them in their own root configurations, which is a scalable division of responsibility.

**Versioning and breaking changes**

Semantic versioning: a new optional variable is minor, renaming a variable or changing a resource address inside the module is major. Address changes inside modules need moved blocks in the module itself, so callers do not destroy resources when upgrading. Publish a changelog and upgrade notes.

**Testing modules**

terraform validate and tflint for static checks. terraform test (since 1.6) runs .tftest.hcl files: run blocks execute plan or apply against real or mocked providers and assert conditions on results. Mock providers (1.7) allow fast tests without cloud credentials. Example tests in CI apply the module in a sandbox account and destroy afterwards. Terratest (Go) remains common for more complex integration tests.

**Count and for_each on modules**

Modules support for_each and count, so one block can create a lake bucket per zone: module "zone" { for_each = toset(["raw", "curated", "marts"]) ... }. Addresses become module.zone["raw"].google_storage_bucket.this.

**Public modules: pros and cons**

They save time and include many best practices, but are large, with many variables and options, and can change in ways you do not control. Many organizations wrap or fork a public module into a smaller internal one with their standards.

**A test assertion like terraform test**

```python
def lake_bucket(name, env):
    return {"name": name, "versioning": True, "uniform_access": True, "force_destroy": env != "prod"}

result = lake_bucket("acme-lake-raw-prod", "prod")
assertions = {"versioning enabled": result["versioning"], "no force destroy in prod": not result["force_destroy"]}
print({k: "pass" if v else "fail" for k, v in assertions.items()})
```

**Output:** {'versioning enabled': 'pass', 'no force destroy in prod': 'pass'}. terraform test runs the module and checks assert blocks the same way.

**Addresses with for_each on a module**

```python
zones = ["raw", "curated", "marts"]
print([f'module.zone["{z}"].google_storage_bucket.this' for z in zones][:2])
```

**Output:** ['module.zone["raw"].google_storage_bucket.this', 'module.zone["curated"].google_storage_bucket.this']. Stable keys keep addresses stable when zones are added or removed.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Public module collections | terraform-aws-modules (community) | terraform-google-modules, Cloud Foundation Fabric |
| Private module registry | HCP Terraform, Git tags | HCP Terraform, Git tags |

## Examples

**HCL: calling a module (not run here)**

```text
module "lake_bucket" {
  source   = "git::https://github.com/acme/tf-modules.git//gcs-lake-bucket?ref=v2.3.0"
  name     = "acme-lake-raw-${var.env}"
  location = "EU"
  labels   = local.labels
  lifecycle_rules = [{ age_days = 30, storage_class = "NEARLINE" }]
}

resource "google_storage_bucket_iam_member" "loader" {
  bucket = module.lake_bucket.name
  role   = "roles/storage.objectCreator"
  member = "serviceAccount:${google_service_account.loader.email}"
}
```

**Python: a module as a function**

```python
def lake_bucket(name, location="EU", versioning=True, labels=None):
    return {"name": name, "location": location, "versioning": versioning, "uniform_access": True, "labels": {"managed_by": "terraform", **(labels or {})}}

raw = lake_bucket("acme-lake-raw-prod", labels={"zone": "raw"})
print(raw["uniform_access"], raw["labels"])
```

**Output:** True {'managed_by': 'terraform', 'zone': 'raw'}. Secure defaults come for free, callers set only what differs.

**SQL: which configurations use an old module version**

```sql
CREATE TABLE usage AS SELECT * FROM (VALUES ('ingest', 'gcs-lake-bucket', 'v2.3.0'), ('marts', 'gcs-lake-bucket', 'v1.8.0'), ('ml', 'gcs-lake-bucket', 'v2.1.0')) AS t(config, module, version);
SELECT config, version FROM usage WHERE CAST(split_part(substr(version, 2), '.', 1) AS INTEGER) < 2;
```

**Result:** marts and v1.8.0. One configuration is still on the old major version.

## Common Pitfalls

- Unpinned module sources, so a change upstream alters every environment
- Modules with dozens of pass-through variables
- Providers configured inside reusable modules
- Breaking changes without a major version

## Interview Questions

**1. Why use modules?**

Reuse, consistency and encoded standards: every team creates resources the approved way.

**2. How do you version modules?**

Registry versions or Git tags with semantic versioning, pinned by callers.

**3. When would you avoid a module?**

When it only wraps one resource or abstracts something that differs every time.

## Interview Answers in Depth

**How would you structure Terraform for a data platform with several teams?**

**Strong answer:** A platform team maintains versioned modules (bucket, dataset, service account with workload identity, Composer, network) with secure defaults and tests. Each environment and team has a small root configuration that composes modules, with its own state and CI pipeline. Shared foundations (organization, network, IAM) live in separate states owned by the platform team.

**Follow-up: how do teams get new module versions?** Pinned versions upgraded through pull requests, with changelogs and moved blocks for address changes.

**What makes a module a breaking change?**

**Strong answer:** Removing or renaming variables or outputs, changing defaults in a risky way, or changing resource addresses without moved blocks.

**Would you use public registry modules?**

**Strong answer:** For well-maintained ones, pinned, after reading them. Often a smaller internal module with our standards is easier to own.

**Trap:** writing a module for every single resource.

## Links

- Variables, Locals and Outputs
- Artifacts, Versioning and Releases
