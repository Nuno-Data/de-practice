# dbt Core vs dbt Cloud

## Summary

Choose between **self-managed dbt and the managed dbt platform** from operations, governance, scheduling and team needs. Product and engine names have changed, so check the version in use.

## Key Concepts

| Area | Self-managed dbt | Managed dbt platform |
|---|---|---|
| Runtime | Your machine or CI | Managed service |
| Scheduling | Your orchestrator | Platform jobs |
| Development | Local editor | Hosted and local options |
| Governance | Your controls | Platform features |
| Cost | Infrastructure and labor | Subscription plus compute |

- **dbt Cloud** is now part of the dbt platform naming
- dbt v2 uses the names dbt for the former Fusion distribution and dbt OSS for Core v2
- Examples in this section were tested with dbt Core 1.12 and DuckDB

## AWS and GCP

| Self-managed job | AWS | GCP |
|---|---|---|
| Run | ECS, MWAA or CodeBuild | Cloud Run jobs, Managed Airflow or Cloud Build |
| Store artifacts | S3 | Cloud Storage |
| Secrets | Secrets Manager | Secret Manager |

## Examples

**The same project can be used by different compatible engines**

```text
select 1 as id, 'portable project' as label
```

```text
dbt build
```

```sql
select label from compatibility;
```

**Result:** portable project

**Python: compare operating effort**

```python
weights = {"low_operations": 5, "custom_control": 3}
choices = {"self-managed": {"low_operations": 2, "custom_control": 5}, "managed": {"low_operations": 5, "custom_control": 3}}
print({name: sum(weights[key] * values[key] for key in weights) for name, values in choices.items()})
```

**Output:** {'self-managed': 25, 'managed': 34} with these example priorities

## Common Pitfalls

- Comparing only license price
- Assuming every engine supports every adapter and feature
- Upgrading production without testing the project

## Interview Questions

**1. When would you self-manage dbt?**

When control and existing operations justify the work.

**2. What does a managed platform add?**

Hosted execution, scheduling, development and governance features.

**3. Why record the engine version?**

Features, behavior and adapter support can differ.

## Links

- Deployment, CI and Slim CI
- Trade-offs and Decision Records
