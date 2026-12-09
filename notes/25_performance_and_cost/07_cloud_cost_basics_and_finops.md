# Cloud Cost Basics and FinOps

## Summary

Cloud cost is **usage times unit price**. For data teams the big items are **compute** (clusters, warehouses, serverless), **data scanned**, **storage**, and **data transfer**. FinOps is the practice of making cost **visible, owned and optimized**: tag everything, show cost per team and per pipeline, set budgets and alerts, and review regularly.

## Key Concepts

| Cost item | Billed by | Typical lever |
|---|---|---|
| Compute clusters | Instance hours | Autoscaling, auto-stop, spot, right-sizing |
| Warehouses | Credits, slots, RPUs or DWUs | Auto-suspend, smaller sizes, workload separation |
| On-demand queries | Bytes scanned | Partitioning, clustering, fewer columns |
| Storage | GB-month by storage class | Lifecycle rules, compression, retention |
| Data transfer | GB out of a region or the internet | Keep compute next to data |
| Requests and API calls | Per million requests | Fewer small files, batching |

**FinOps phases**

- Inform: allocation with tags or labels, dashboards, cost per unit
- Optimize: rightsizing, commitments, removing waste
- Operate: budgets, alerts, reviews, cost in design decisions

**Pricing models**

- On-demand: flexible, highest unit price
- Commitments: savings plans, reserved capacity, committed use discounts
- Spot or preemptible: large discounts, can be taken away

## Deep Dive

**Why data teams own cost**

Data platforms are often among the largest cloud bills because they scan, store and move large volumes. Cost is now an interview topic: a design that ignores cost is incomplete, and many companies ask "how would you reduce the cost of this platform?". The mindset is cost as a non-functional requirement with a target, just like latency.

**How you are billed**

Compute is billed per second or per hour of instances, per DPU-hour or vCPU-hour for serverless, per credit for warehouses (Snowflake), per slot-hour or bytes scanned (BigQuery editions or on-demand), or per RPU-hour (Redshift Serverless). Storage is billed per GB-month by class, plus request charges. Network transfer is billed for traffic leaving a region or the cloud, and sometimes between zones. Managed services add per-request or per-hour fees on top.

**Allocation: make cost visible**

You cannot optimize what nobody owns. Tag or label every resource with team, project, environment and pipeline, and enforce tags with policy. Separate accounts or projects per environment and team. Export billing data to a warehouse table (AWS Data Exports to S3, GCP billing export to BigQuery) and build dashboards. For shared warehouses, attribute cost by query using job metadata and query tags.

**Unit economics**

A total bill going up may be fine if the business grew. Unit costs make it meaningful: cost per TB processed, per pipeline run, per dashboard, per thousand events, per active customer. Trends in unit cost show whether efficiency improves.

**Optimize: the usual order**

Remove waste first: idle clusters, unused tables, forgotten development resources, oversized warehouses. Then reduce usage: incremental processing, partition pruning, less frequent refreshes. Then lower the price: spot capacity, right-sized instances, newer instance generations, commitments for steady baseline usage. Commitments come last because they lock in spending; buy them for the stable minimum, not the peak.

**Operate: build it into the routine**

Budgets with forecast alerts, anomaly detection on daily spend, a monthly review with each team, cost shown in pull requests for infrastructure changes, and cost included in design documents. Guardrails such as maximum bytes billed per query or auto-suspend policies prevent surprises.

**Who is responsible**

FinOps is shared: engineers make cost-aware choices, finance forecasts and buys commitments, and leadership sets targets. The FinOps Foundation describes the lifecycle as Inform, Optimize and Operate.

**Forecasting with growth**

```python
monthly = 20_000
growth = 0.05
year = [round(monthly * (1 + growth) ** m) for m in range(12)]
print(year[-1], sum(year))
```

**Output:** 34207 318344. Five percent growth a month means the December bill is 71 percent higher than January's; a flat budget of 240,000 would be exceeded by about a third.

**Commitment sizing from hourly usage**

```python
hourly_vcpu = [40, 42, 38, 45, 120, 130, 41, 39, 44, 40, 125, 43]
baseline = sorted(hourly_vcpu)[len(hourly_vcpu) // 10]
print(baseline, min(hourly_vcpu))
```

**Output:** 39 38. Commit to about the usage you have almost all the time (here near the 10th percentile), and cover the peaks with on-demand or spot capacity.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Cost reports | Cost Explorer, Cost and Usage Report (Data Exports) | Cloud Billing reports, billing export to BigQuery |
| Budgets and alerts | AWS Budgets, Cost Anomaly Detection | Budgets and alerts, anomaly detection |
| Allocation | Cost allocation tags | Labels and projects |
| Commitments | Savings Plans, Reserved Instances | Committed use discounts |
| Recommendations | Compute Optimizer, Trusted Advisor | Recommender |

## Examples

**SQL: cost per team from a billing export**

```sql
CREATE TABLE billing AS SELECT * FROM (VALUES ('analytics', 'warehouse', 4200.0), ('analytics', 'storage', 300.0), ('ml', 'compute', 2600.0), (NULL, 'compute', 900.0)) AS t(team, service, usd);
SELECT coalesce(team, 'untagged') AS team, sum(usd) AS usd FROM billing GROUP BY ALL ORDER BY usd DESC;
```

**Result:** analytics 4500, ml 2600, untagged 900. Untagged spend is the first thing to fix, because nobody owns it.

**Python: unit cost**

```python
monthly_usd = 18_000
pipelines = 120
tb_processed = 450
print(round(monthly_usd / pipelines), round(monthly_usd / tb_processed, 1))
```

**Output:** 150 40.0. Cost per pipeline and per TB processed are easier to discuss than a total bill.

**Python: budget alert thresholds**

```python
budget = 20_000
spent, day, days = 13_500, 18, 30
forecast = spent / day * days
print(round(forecast), [p for p in (50, 80, 100) if forecast >= budget * p / 100])
```

**Output:** 22500 [50, 80, 100]. The forecast already passes 100 percent with 12 days left: act now, not at month end.

## Common Pitfalls

- No tags, so nobody owns the cost
- Looking at the bill once a month
- Optimizing small items while the biggest is ignored
- Commitments bought before usage is stable

## Interview Questions

**1. What is FinOps?**

A practice that makes cloud cost visible and owned, so teams balance speed, cost and quality with data.

**2. What usually dominates cost in a data platform?**

Compute and data scanned; storage is usually smaller.

**3. How do you allocate cost to teams?**

Tags or labels, separate projects or accounts, and warehouse query attribution.

## Interview Answers in Depth

**How would you reduce the cloud cost of a data platform by 30 percent?**

**Strong answer:** Start with visibility: billing export by service, team and pipeline, and the top 20 cost items. Typical quick wins are idle or oversized compute, warehouses without auto-suspend, dashboards refreshing too often, full rebuilds that could be incremental, unpartitioned scans, and old data in expensive storage. Then use spot for batch work and commitments for the stable baseline. I would track unit cost so savings are not hidden by growth, and agree with users on any SLA changes.

**Follow-up: which would you do first?** The largest item with the lowest risk: usually idle compute and the top few expensive queries.

**Trap:** promising savings without measuring where the money goes.

**Why is data transfer an important cost?**

**Strong answer:** Moving data out of a region or the cloud is billed per GB, so cross-region pipelines and exporting large datasets can cost more than the compute. Keep processing in the same region as the data and send only results.

## Links

- Reducing Warehouse and Compute Costs
- AWS Overview: Accounts, Regions, Billing
- GCP Overview: Projects, Regions, Billing
