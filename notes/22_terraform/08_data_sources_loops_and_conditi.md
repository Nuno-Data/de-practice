# Data Sources, Loops and Conditionals

## Summary

**Data sources** read existing objects without managing them. **count** and **for_each** create many resources from one block, **for expressions** transform collections, **dynamic blocks** generate nested blocks, and the **conditional expression** chooses values. Prefer for_each with stable keys over count.

## Key Concepts

| Feature | Use |
|---|---|
| data block | Look up existing resources (an account ID, a network, a secret) |
| count | N copies, addressed by index [0], [1] |
| for_each | One copy per map key or set item, addressed by key ["raw"] |
| for expression | [for x in list : upper(x)], {for k, v in map : k => v} |
| dynamic block | Repeat nested blocks such as rules or ingress entries |
| condition ? a : b | Choose a value, also count = var.enabled ? 1 : 0 |

**Useful functions**

- merge, lookup, try, coalesce, concat, flatten, setproduct
- cidrsubnet for network ranges, format and join for names
- toset to use a list with for_each

**count versus for_each**

- Removing an item from the middle of a count list shifts indexes and replaces later resources
- for_each keys stay stable, so only the removed item is destroyed

## Deep Dive

**Data sources**

A data block asks a provider to read something during plan: the current account ID, a VPC by tag, an existing service account, a secret version, a policy document. Data sources make configurations portable (no hardcoded IDs) and connect to things other teams manage. If a data source depends on a resource being created in the same run, its read is deferred to apply and dependent values become unknown, so prefer direct references to resources you manage. The aws_iam_policy_document and google_iam_policy data sources build policy JSON from HCL, which is easier to read and validate than raw JSON strings.

**count**

count = N creates instances addressed by index. It is ideal for an on/off switch (count = var.enable_backup ? 1 : 0, then reference with one(resource[*].id) or [0]). For lists of distinct items it is dangerous: removing an element shifts every later index, and Terraform updates or replaces those resources to match new positions. With buckets or datasets, that can destroy data.

**for_each**

for_each over a map or set of strings creates instances addressed by key, with each.key and each.value. Keys must be known at plan time, so do not use values produced by resources being created (like generated IDs) as keys. Build maps in locals from your inputs: { for d in var.datasets : d.name => d }. Adding or removing an item affects only that key.

**for expressions**

List form [for s in var.subnets : s.cidr], map form { for k, v in var.datasets : k => v.location }, with filtering (if v.enabled) and grouping (... to group values by key into lists). flatten turns nested structures into flat lists, the standard trick for "one IAM binding per dataset per group": flatten a list of lists, then turn it into a map with a composite key like "${dataset}/${group}" for for_each.

**dynamic blocks**

Nested configuration blocks (lifecycle rules in a bucket, ingress rules, access entries in a dataset) can be generated with dynamic "lifecycle_rule" { for_each = var.rules content { ... } }. Use them for repeated nested blocks driven by input; avoid them when a static block is clearer.

**Conditionals and null**

condition ? a : b chooses values; both sides must have compatible types. Setting an argument to null means "not set", letting the provider default apply, which is cleaner than conditional duplication of resources. try() returns the first expression that evaluates without error, useful with optional nested attributes; coalesce returns the first non-null, non-empty value.

**Functions worth knowing**

merge for maps, concat for lists, lookup with default, contains, keys, values, toset, distinct, flatten, setproduct for combinations, cidrsubnet and cidrhost for networks, jsonencode and yamldecode for policies and config files, templatefile for rendering files, format and join for names. terraform console evaluates expressions interactively, a quick way to test them.

**Readability**

Complex expressions are hard to review. Prepare data structures in locals with clear names, keep resource blocks simple, and comment non-obvious transformations.

**flatten for IAM bindings per dataset and group**

```python
access = {"raw": ["engineers"], "marts": ["analysts", "engineers"]}
bindings = [{"dataset": d, "group": g} for d, groups in access.items() for g in groups]
as_map = {f"{b['dataset']}/{b['group']}": b for b in bindings}
print(sorted(as_map))
```

**Output:** ['marts/analysts', 'marts/engineers', 'raw/engineers']. Composite keys give each binding a stable address for for_each.

**try and coalesce**

```python
datasets = {"raw": {}, "marts": {"retention": {"days": 90}}}

def retention(d, default=30):
    try:
        return d["retention"]["days"]
    except KeyError:
        return default

print({k: retention(v) for k, v in datasets.items()})
```

**Output:** {'raw': 30, 'marts': 90}. Like try(each.value.retention.days, 30) in HCL.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Common data sources | aws_caller_identity, aws_iam_policy_document, aws_vpc | google_project, google_client_config, google_compute_network |

## Examples

**HCL: for_each and a data source (not run here)**

```text
data "google_project" "this" {}

variable "datasets" {
  type    = map(string)
  default = { raw = "Raw landing data", marts = "Business marts" }
}

resource "google_bigquery_dataset" "this" {
  for_each    = var.datasets
  dataset_id  = each.key
  description = each.value
  location    = "EU"
  labels      = { project_number = data.google_project.this.number }
}
```

**Python: count shifts, for_each does not**

```python
before = ["raw", "staging", "marts"]
after = ["raw", "marts"]
count_changes = [f"[{i}] {b} -> {a}" for i, (b, a) in enumerate(zip(before, after)) if a != b] + [f"[{len(after)}] destroy"]
each_changes = [f'["{k}"] destroy' for k in set(before) - set(after)]
print(count_changes, each_changes)
```

**Output:** ['[1] staging -> marts', '[2] destroy'] ['["staging"] destroy']. With count, the marts resource is rewritten in place of staging and index 2 is destroyed; with for_each only staging goes.

**Python: cidrsubnet**

```python
import ipaddress

def cidrsubnet(prefix, newbits, netnum):
    return str(list(ipaddress.ip_network(prefix).subnets(prefixlen_diff=newbits))[netnum])

print([cidrsubnet("10.20.0.0/16", 8, i) for i in range(3)])
```

**Output:** ['10.20.0.0/24', '10.20.1.0/24', '10.20.2.0/24'], the same as Terraform's cidrsubnet("10.20.0.0/16", 8, i).

**Python: setproduct for environment and region pairs**

```python
from itertools import product

pairs = {f"{e}-{r}": {"env": e, "region": r} for e, r in product(["dev", "prod"], ["eu", "us"])}
print(sorted(pairs))
```

**Output:** ['dev-eu', 'dev-us', 'prod-eu', 'prod-us']. A map with stable keys, ready for for_each.

## Common Pitfalls

- count over a list of names, so removing one recreates others
- for_each over values known only after apply, which fails at plan
- Data sources that read resources managed in the same configuration instead of referencing them
- Complex nested expressions nobody can review

## Interview Questions

**1. count or for_each?**

for_each with stable keys for collections, count only for on/off or truly identical copies.

**2. What is a data source?**

A read-only lookup of something that exists outside this configuration.

**3. How do you create a resource only in prod?**

count = var.env == "prod" ? 1 : 0, or for_each over an empty or one-item map.

## Interview Answers in Depth

**You need one IAM binding per group per dataset. How?**

**Strong answer:** Flatten the nested input into a list of dataset and group pairs in a local, convert it to a map keyed by "dataset/group", and use for_each on the binding resource. Keys stay stable when groups change.

**Follow-up: why not count?** Removing one entry would shift indexes and recreate unrelated bindings.

**Why does my for_each fail with "known only after apply"?**

**Strong answer:** The keys depend on values computed during apply. Use keys from inputs or static names, and keep computed values in each.value only.

**When do you use a data source?**

**Strong answer:** To read things managed elsewhere, like a shared network or account ID, or to build policy documents. Not for resources managed in the same configuration.

**Trap:** using count with a list of bucket names.

## Links

- Providers and Resources
- BigQuery Fundamentals
