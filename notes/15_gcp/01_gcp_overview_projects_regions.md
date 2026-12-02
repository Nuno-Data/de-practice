# GCP Overview: Projects, Regions, Billing

## Summary

Google Cloud organizes resources through **organizations, folders and projects**. Choose regions, permissions, labels and budgets before creating data services.

## Key Concepts

| Item | Purpose |
|---|---|
| Organization and folder | Group and govern projects |
| Project | Resource, API and billing boundary |
| Region | Geographic location |
| Zone | Failure area within a region |
| Billing account | Pays for linked projects |
| Label | Classify usage |

- Data location affects compliance, speed and transfer cost
- Budgets alert. They do not automatically stop all spending

## AWS and GCP

| Concept | AWS | GCP |
|---|---|---|
| Main boundary | Account | Project |
| Grouping | Organizations and OUs | Organization and folders |
| Cost labels | Tags | Labels |
| Budget | AWS Budgets | Cloud Billing budgets |

## Examples

**Python: validate resource labels**

```python
required = {"environment", "owner", "cost_center"}
labels = {"environment": "dev", "owner": "data"}
print(sorted(required - labels.keys()))
```

**Output:** ['cost_center']

**Python: find cross-region movement**

```python
resources = {"bucket": "EU", "job": "us-central1", "dataset": "EU"}
print(resources["bucket"] == resources["dataset"], resources["job"] == resources["dataset"])
```

**Output:** True False. Real multi-region and region compatibility needs service-specific rules.

**SQL: summarize invented billing**

```sql
CREATE TABLE billing AS SELECT * FROM (VALUES ('sales', 'BigQuery', 20), ('sales', 'Storage', 5), (NULL, 'BigQuery', 10)) AS t(team, service, cost);
SELECT COALESCE(team, 'unlabeled') AS team, SUM(cost) AS cost FROM billing GROUP BY 1 ORDER BY 1;
```

**Result:** sales 25, unlabeled 10

**gcloud: inspect before creating**

```text
gcloud config list
gcloud projects describe PROJECT_ID
gcloud services list --enabled --project PROJECT_ID
```

## Common Pitfalls

- Using one project for every environment
- Choosing locations separately
- Treating a budget alert as a spending cap

## Interview Questions

**1. What is a project?**

A boundary for resources, APIs, permissions and billing.

**2. Region or zone?**

A region is a geographic location. A zone is a deployment area within it.

**3. How do you attribute cost?**

Use projects, labels, billing exports and owners.

## Links

- Cloud Cost Basics and FinOps
- Environments: Dev, Test, Prod
