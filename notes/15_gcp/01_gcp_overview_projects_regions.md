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

## Deep Dive

**The project is the unit of almost everything**

APIs are enabled per project, quotas are counted per project, most permissions are given on it, and costs are grouped by it. So the design of projects is the first architecture decision. A common pattern: one project per environment and domain, such as sales-dev and sales-prod, plus shared projects for network, logging and CI. With one project for everything, a developer who can delete a test dataset can probably delete the real one.

**The hierarchy is inheritance**

Organization, folders, projects, resources. A role given on a folder works in every project below it, including those created later. Policies work in the same direction: organization policies may forbid public IP addresses, service account keys or certain regions. IAM says who may do something. An organization policy says what nobody may do. Interviewers like this distinction.

**Region, multi-region, zone**

A zone is a failure area. A region is several zones with low latency between them. A multi-region such as EU places data in several regions. BigQuery datasets have a location which cannot be changed later. A query cannot join a dataset in EU with one in europe-west1 in the ordinary way, so decide the location once for the whole platform. Moving afterwards is a copy of everything.

**Follow the bytes**

Cost surprises often come from data that moves: between regions, out to the internet, or to another cloud. Reading 10 TB per day in another region at an illustrative 0.02 per GB is 200 per day, 6,000 per month, for nothing. Put storage, processing and warehouse in one location, and make every exception explicit.

**Global resources**

The VPC network is global and subnets are regional, unlike AWS where the VPC is regional. Load balancers and Pub/Sub topics are global by nature, though Pub/Sub storage locations can be restricted by policy. For data residency you must check each service, not only the bucket.

**Billing export is your analytics**

Send detailed billing export to BigQuery from the first day, because it does not fill the past completely. Then cost per label, project, service and SKU is a SQL query. Labels must exist when the resource is created and for BigQuery jobs also on jobs. A budget alert arrives after the spending was recorded, often hours later. It is information and not a brake. Real brakes are quotas, maximum bytes billed and capacity limits.

**Quotas**

Two kinds: rate (requests per minute) and allocation (number of CPUs, slots). New projects have low limits and increases may need days. A launch that depends on 2,000 CPUs needs a request weeks before. Put critical workloads in their own project so that a test cannot consume their quota.

**Infrastructure as code**

Create projects, APIs, networks, datasets and IAM with Terraform. State in a bucket with versioning and locking, separate per environment. Console changes at night are written back or removed the next day.

**Committed use and discounts**

Commitments lower compute and BigQuery capacity prices in return for one or three years. Commit only the stable base, such as the minimum use of the last three months, and leave peaks flexible.

**How to speak about GCP from AWS experience**

Project is close to account, service account to role used by workloads, VPC is global, BigQuery is serverless and not a cluster. Saying what is different, and not only the equivalent name, shows understanding.

**Cost of the wrong region**

```python
tb_per_day, price_per_gb = 10, 0.02
print(round(tb_per_day * 1000 * price_per_gb), round(tb_per_day * 1000 * price_per_gb * 30))
```

**Output:** 200 6000 per day and month, with an illustrative price

**Untagged spending from a billing export**

```sql
CREATE OR REPLACE TABLE billing AS SELECT * FROM (VALUES ('bq', 'sales', 120), ('storage', NULL, 60), ('bq', 'ml', 80), ('vm', NULL, 140)) AS t(service, team, eur);
SELECT ROUND(100.0 * SUM(eur) FILTER (WHERE team IS NULL) / SUM(eur), 1) AS unlabelled_pct FROM billing;
```

**Result:** 50.0 percent has no owner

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

## Interview Answers in Depth

**How would you organize projects for a data platform?**

**Strong answer:** Folders by environment, projects by domain and environment, shared projects for network, security logs and CI. Roles go to groups at the lowest useful level, organization policies set guardrails, everything in Terraform, billing export and labels from the beginning.

**Follow-up: why not one project?** Quotas, permissions, cost and mistakes are then shared.

**A BigQuery join fails because of locations. Why?**

**Strong answer:** Datasets are in different locations and a normal query runs in one. I copy one dataset, replicate it, or redesign. The real fix is a location standard.

**Trap:** choosing regions per team preference.

**How do you prevent a surprising bill?**

**Strong answer:** Limits before alerts: query byte limits, quotas, capacity caps, auto-stop. Then budgets, anomaly review, labels and weekly top costs from the export.

## Links

- Cloud Cost Basics and FinOps
- Environments: Dev, Test, Prod
