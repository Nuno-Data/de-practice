# IAM and Service Accounts

## Summary

IAM grants a **principal a role on a resource**. Service accounts identify workloads and should have only the access they need.

## Key Concepts

| Term | Meaning |
|---|---|
| Principal | User, group, service account or federated identity |
| Permission | One allowed action |
| Role | Set of permissions |
| Policy binding | Connects principals and roles |
| Workload Identity Federation | External identity without a long-lived key |

- Parent grants can be inherited
- Prefer predefined or carefully designed custom roles over basic roles
- Avoid service-account key files when identity federation works

## AWS and GCP

| Concept | AWS | GCP |
|---|---|---|
| Workload identity | IAM role | Service account |
| Temporary external access | IAM federation | Workload Identity Federation |
| Access analysis | IAM Access Analyzer | IAM recommender and Policy Analyzer |

## Examples

**Python: least-privilege check (simulation)**

```python
needed = {"bigquery.jobs.create", "bigquery.tables.getData"}
granted = needed | {"bigquery.tables.delete"}
print(sorted(granted - needed), needed <= granted)
```

**Output:** ['bigquery.tables.delete'] True

**Python: inherited access (simulation)**

```python
grants = {"organization": {"auditor"}, "project": {"engineer"}, "dataset": {"analyst"}}
effective = set().union(*grants.values())
print(sorted(effective))
```

**Output:** ['analyst', 'auditor', 'engineer']. Real policies also include denies and conditions.

**Python: find risky key age**

```python
keys = [{"account": "loader", "days": 12}, {"account": "old", "days": 180}]
print([key["account"] for key in keys if key["days"] > 90])
```

**Output:** ['old']

**gcloud: grant a role after review**

```text
gcloud projects add-iam-policy-binding PROJECT_ID --member="serviceAccount:loader@PROJECT_ID.iam.gserviceaccount.com" --role="roles/bigquery.jobUser"
```

## Common Pitfalls

- Granting Editor to a pipeline
- Committing a JSON key
- Forgetting job and data permissions are separate in BigQuery

## Interview Questions

**1. Service account or user account?**

A service account represents a workload. A user account represents a person.

**2. Why federation?**

It avoids long-lived downloaded keys.

**3. What does least privilege mean?**

Only the access needed, for the needed resource and time.

## Links

- Access Control: RBAC and ABAC
- Secrets Management
