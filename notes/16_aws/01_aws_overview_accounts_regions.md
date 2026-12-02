# AWS Overview: Accounts, Regions, Billing

## Summary

AWS separates work with **accounts, organizations, Regions and Availability Zones**. Plan ownership, access, location and cost before creating data services.

## Key Concepts

| Item | Purpose |
|---|---|
| Account | Security, resource and billing boundary |
| Organization | Groups and governs accounts |
| Region | Geographic location |
| Availability Zone | Isolated location within a Region |
| Tag | Attributes resources and cost |
| Service control policy | Limits available account permissions |

- Separate production from experiments
- Budgets provide alerts and can support actions, but are not an instant universal spending cap

## AWS and GCP

| Concept | AWS | GCP |
|---|---|---|
| Main boundary | Account | Project |
| Grouping | Organizations and OUs | Organization and folders |
| Cost labels | Tags | Labels |

## Examples

**Python: validate tags**

```python
required = {"environment", "owner", "cost_center"}
tags = {"environment": "dev", "owner": "data"}
print(sorted(required - tags.keys()))
```

**Output:** ['cost_center']

**SQL: attribute invented cost**

```sql
CREATE TABLE costs AS SELECT * FROM (VALUES ('sales', 'Redshift', 40), ('sales', 'S3', 5), (NULL, 'Glue', 10)) AS t(team, service, cost);
SELECT COALESCE(team, 'untagged') AS team, SUM(cost) AS cost FROM costs GROUP BY 1 ORDER BY 1;
```

**Result:** sales 45, untagged 10

**Python: check Region alignment**

```python
regions = {"bucket": "eu-west-1", "job": "eu-west-1", "warehouse": "us-east-1"}
print([name for name, region in regions.items() if region != regions["bucket"]])
```

**Output:** ['warehouse']

**AWS CLI: confirm identity and Region**

```text
aws sts get-caller-identity
aws configure get region
```

## Common Pitfalls

- Using the root user for daily work
- Mixing production and experiments
- Ignoring data transfer between Regions and zones

## Interview Questions

**1. Account or Region?**

An account is an administrative boundary. A Region is a geographic location.

**2. Why use several accounts?**

To isolate environments, teams, permissions and cost.

**3. How do you attribute cost?**

Use accounts, tags, billing data and owners.

## Links

- Cloud Cost Basics and FinOps
- GCP Overview: Projects, Regions, Billing
