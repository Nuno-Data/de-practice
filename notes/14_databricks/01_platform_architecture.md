# Platform Architecture

## Summary

Databricks combines managed compute, lakehouse tables, governance and developer tools. Learn the difference between the **control plane, compute plane, storage and catalog**.

## Key Concepts

| Part | Responsibility |
|---|---|
| Control plane | Manages workspaces, jobs and metadata services |
| Compute plane | Runs data processing |
| Storage | Holds table and file data |
| Unity Catalog | Governs data and AI assets |
| Workspace | Collaborative environment |

- Serverless compute is operated by Databricks
- Classic compute runs in the customer's cloud account
- Exact networking and storage depend on cloud and setup

## AWS and GCP

| Part | Databricks on AWS | Databricks on GCP |
|---|---|---|
| Storage | S3 | Cloud Storage |
| Identity | Databricks identities and IAM setup | Databricks identities and Google Cloud setup |
| Native alternatives | EMR, Glue, Athena, Redshift | Managed Service for Apache Spark, BigQuery |

## Examples

**Python: separate the responsibilities**

```python
services = {
    "control": ["workspace", "job scheduling"],
    "compute": ["spark", "sql warehouse"],
    "storage": ["delta files"],
    "governance": ["unity catalog"],
}
print(next(name for name, parts in services.items() if "spark" in parts))
```

**Output:** compute

**Python: trace a query**

```python
steps = ["authenticate", "check permissions", "plan", "read allowed files", "return result"]
print(" -> ".join(steps))
```

**Output:** the five steps in order

**SQL: inspect the current context on Databricks**

```text
SELECT current_catalog(), current_schema(), current_user();
```

## Common Pitfalls

- Mixing control and compute responsibilities
- Assuming serverless and classic networking are identical
- Giving users direct storage access that bypasses governance

## Interview Questions

**1. What is the control plane?**

The services that manage the platform and coordinate work.

**2. Serverless or classic compute?**

Databricks operates serverless compute. Classic compute uses resources in the customer's cloud account.

**3. Where is the data?**

In configured cloud storage, with access governed through platform controls.

## Links

- Lake vs Warehouse vs Lakehouse
- Architecture: Driver, Executors, Cluster Manager
