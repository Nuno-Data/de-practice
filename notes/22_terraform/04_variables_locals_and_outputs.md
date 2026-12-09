# Variables, Locals and Outputs

## Summary

**Variables** are inputs, **locals** are named expressions inside a module, and **outputs** expose values to users, other modules or other configurations. Together they make configurations reusable across environments without copying code.

## Key Concepts

| Block | Purpose | Example |
|---|---|---|
| variable | Input with type, default, description, validation | var.env |
| locals | Computed values reused in the module | local.name_prefix |
| output | Value exposed after apply | output "bucket_name" |

**Variable features**

- Types: string, number, bool, list, set, map, object, tuple, optional attributes
- validation blocks with condition and error_message
- sensitive = true hides values in plan output (they are still in state)
- nullable = false refuses null

**Where values come from (later wins)**

- Environment variables TF_VAR_name
- terraform.tfvars, then terraform.tfvars.json
- *.auto.tfvars files in alphabetical order
- -var and -var-file on the command line, in the order given

## Deep Dive

**Designing inputs**

Variables are the interface of a module. Each should have a type, a description and, where sensible, a default. Prefer structured types: a map of objects for datasets with optional attributes is easier to use and validate than five parallel lists. Optional attributes with defaults (optional(string, "EU")) keep caller code short. Validation blocks catch mistakes at plan time with clear messages: allowed environments, naming patterns, CIDR ranges, retention limits. Since Terraform 1.9, validations can reference other variables.

**Locals for clarity**

Locals name intermediate values: a naming prefix, merged labels, a computed map for for_each, flags such as is_prod. They remove repetition and make intent obvious. Avoid locals that only rename a variable, and very long expressions: split them into several named steps.

**Outputs as contracts**

Outputs expose what others need: IDs, names, ARNs, endpoints, service account emails. Module outputs are the only way callers see inside a module. Root outputs can be read by other configurations through the terraform_remote_state data source or, better, by publishing values to a parameter store and reading them there, which avoids giving read access to entire state files. Mark outputs sensitive when they contain secrets.

**Sensitive values**

sensitive = true redacts values in plan and output, and propagates to expressions using them. It does not encrypt state: the values are stored there in plain text. Ephemeral values (variables and outputs marked ephemeral, and ephemeral resources, added in Terraform 1.10) are never written to state or plan; write-only arguments (1.11) let some resources receive secrets such as database passwords without storing them. Use these where providers support them, otherwise protect state strictly.

**Value sources and precedence**

Terraform assigns values from, in increasing precedence: environment variables TF_VAR_name, terraform.tfvars, terraform.tfvars.json, *.auto.tfvars and *.auto.tfvars.json in lexical order, then -var and -var-file options in command-line order. Defaults apply when nothing sets a value; a variable without default and without value makes plan prompt or, with -input=false, fail. For CI, prefer explicit -var-file=envs/prod.tfvars and TF_VAR_ for injected values like an image digest.

**Types and conversions**

Terraform converts automatically between compatible types (a list to a set, a number to a string), which can hide mistakes. Sets are unordered and cannot be indexed. Objects require all attributes unless optional. Use any sparingly; it removes type checking.

**Naming and labels in locals**

A common pattern builds names like "${local.prefix}-${each.key}" and merges labels: merge(local.common_labels, each.value.labels). Consistent names and labels drive cost reports, ownership and access policies; cloud naming rules (bucket names lowercase and globally unique, BigQuery dataset IDs with underscores, not hyphens) should be enforced by validation.

**Validation of names**

```python
import re

rules = {"bucket": r"^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$", "dataset": r"^[A-Za-z0-9_]{1,1024}$"}
tests = [("bucket", "acme-lake-raw-prod"), ("bucket", "Acme_Lake"), ("dataset", "sales_marts"), ("dataset", "sales-marts")]
print([(kind, name, bool(re.match(rules[kind], name))) for kind, name in tests])
```

**Output:** acme-lake-raw-prod True, Acme_Lake False, sales_marts True, sales-marts False. A validation block catches these at plan time instead of failing during apply. Simplified rules.

**Merging labels with per-item overrides**

```python
common = {"team": "data", "env": "prod", "managed_by": "terraform"}
datasets = {"raw": {"labels": {}}, "finance": {"labels": {"team": "finance", "pii": "true"}}}
final = {k: {**common, **v["labels"]} for k, v in datasets.items()}
print(final["finance"])
```

**Output:** {'team': 'finance', 'env': 'prod', 'managed_by': 'terraform', 'pii': 'true'}. Like merge(local.common, each.value.labels): later maps win.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Values from a store | SSM Parameter Store data source | Secret Manager data source |
| Naming rules to validate | S3 bucket names globally unique, lowercase | Cloud Storage bucket names globally unique, lowercase |

## Examples

**HCL: typed, validated variables (not run here)**

```text
variable "env" {
  type        = string
  description = "Deployment environment"
  validation {
    condition     = contains(["dev", "test", "prod"], var.env)
    error_message = "env must be dev, test or prod."
  }
}

variable "datasets" {
  type = map(object({
    location = optional(string, "EU")
    ttl_days = optional(number)
  }))
}

locals {
  prefix = "acme-${var.env}"
  labels = { env = var.env, team = "data" }
}

output "dataset_ids" {
  value = [for k, d in google_bigquery_dataset.this : d.dataset_id]
}
```

**Python: variable precedence**

```python
sources = [("TF_VAR_env", {"env": "dev", "region": "eu-west-1"}), ("terraform.tfvars", {"env": "test"}), ("b.auto.tfvars", {"region": "eu-central-1"}), ("-var", {"env": "prod"})]
final = {}
for _, values in sources:
    final.update(values)
print(final)
```

**Output:** {'env': 'prod', 'region': 'eu-central-1'}. Command-line values win over files, files over environment variables.

**Python: optional attributes with defaults**

```python
datasets = {"raw": {}, "marts": {"location": "US", "ttl_days": 30}}
resolved = {k: {"location": v.get("location", "EU"), "ttl_days": v.get("ttl_days")} for k, v in datasets.items()}
print(resolved)
```

**Output:** {'raw': {'location': 'EU', 'ttl_days': None}, 'marts': {'location': 'US', 'ttl_days': 30}}

## Common Pitfalls

- Variables without types or descriptions
- Assuming sensitive = true keeps values out of state
- Secrets in committed .tfvars files
- Too many variables, making a module harder to use than copying code

## Interview Questions

**1. Variable or local?**

Variables are inputs set by callers. Locals are internal computed values.

**2. Does sensitive = true protect a secret?**

It hides it in output, but it is still stored in state, so protect the state.

**3. Which value wins: tfvars or -var?**

-var and -var-file on the command line win, in the order given.

## Interview Answers in Depth

**How do you pass a database password to Terraform safely?**

**Strong answer:** Not in tfvars or code. Generate it in the secret manager or with an ephemeral resource, use write-only arguments where the provider supports them, otherwise read it via a data source and accept that it is in state, which is encrypted and access-restricted. Better still, use IAM authentication and avoid passwords.

**Follow-up: does sensitive = true solve it?** No, it only hides output.

**How would you share values between two Terraform configurations?**

**Strong answer:** Outputs published to a parameter store or read with terraform_remote_state, with read access limited. For loose coupling, data sources looking up resources by name also work.

**What makes a good module interface?**

**Strong answer:** Few, typed, documented variables with validation and secure defaults, structured inputs, and useful outputs.

**Trap:** exposing every argument of every resource as a variable.

## Links

- Modules
- Secrets Management
