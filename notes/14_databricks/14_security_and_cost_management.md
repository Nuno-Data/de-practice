# Security and Cost Management

## Summary

Protect data through identity, least privilege and governed access. Control cost through **compute choices, limits, usage attribution and efficient workloads**.

## Key Concepts

| Area | Control |
|---|---|
| Identity | Groups and service principals |
| Data access | Unity Catalog privileges |
| Secrets | Managed secret storage |
| Network | Approved connectivity |
| Audit | System and cloud logs |
| Cost | Tags, budgets and stop rules |

- Review both platform and cloud-provider charges
- Cost limits should not silently stop critical recovery work

## Deep Dive

**Security in layers**

Identity (single sign-on, provisioning of groups, service principals), network (private connectivity, IP lists, egress control), data (Unity Catalog, masks), secrets, compute (policies, modes), audit (system tables and cloud logs), and process (reviews). A single strong layer does not compensate for an open one: excellent table grants and a public bucket equal no protection.

**Identity**

Groups from the identity provider, synchronized automatically, so leavers lose access at once. Service principals for jobs. Tokens short-lived through OAuth, personal access tokens limited or disabled. Admins few, with separate accounts.

**Egress**

A notebook can send data to any internet address, unless egress is limited. Serverless network policies and classic firewalls restrict destinations. For sensitive data this is the question security teams ask first. Packages then come from an internal mirror.

**Secrets**

Secret scopes hide values in output in simple cases, but a user who may read a secret can print it in pieces. Redaction is not security. Give permission by scope, prefer identity without secrets, rotate.

**Audit questions you should be able to answer by SQL**

Who read table X last week? Which grants changed? Which tokens exist? Which jobs run as persons? Which tables have no owner? System tables (access, billing, compute, jobs, query history) make this possible where enabled.

**Cost: find before fixing**

billing usage joined with list prices gives cost by workspace, product, job, warehouse, user, tag. Sort by cost. Typically a few jobs and one idle warehouse produce most. Fix the top five. The example shows concentration.

**Common savings in order**

All-purpose to job compute. Auto-stop of warehouses and clusters. Schedules that are more frequent than data arrival. Full rebuilds to incremental. Small files and missing clustering. Oversized clusters. Spot for retryable work. Retention and unused tables. Old runtime to newer. Each has numbers, therefore start from measurement.

**Attribution**

Tags enforced by policies: team, environment, cost center. Serverless usage policies for serverless. Untagged cost reported weekly with a goal under 5 percent. Without attribution nobody feels responsible.

**Budgets are not brakes**

A budget alert informs. It does not stop compute. Hard limits (maximum workers, timeouts, query limits, policies) stop. But a hard stop of the production pipeline at month end may cost more than the overrun. Separate: hard limits for exploration, alerts for production.

**Unit cost**

Cost per 1,000 orders processed or per dashboard user. Total cost may rise because the company grows, which is good. Unit cost rising is the problem. Managers understand this sentence.

**Privacy and compliance**

Classification tags, masks by policy, deletion process, retention, region. Keep evidence: policy as code, access review each quarter, restore test.

**Concentration of cost**

```sql
CREATE OR REPLACE TABLE cost AS SELECT * FROM (VALUES ('etl_main', 500), ('idle_wh', 300), ('ml', 90), ('a', 40), ('b', 30), ('c', 25), ('d', 15)) AS t(item, eur);
SELECT item, eur, ROUND(100.0 * SUM(eur) OVER (ORDER BY eur DESC) / SUM(eur) OVER (), 1) AS running_pct FROM cost ORDER BY eur DESC LIMIT 3;
```

**Result:** etl_main reaches 50.0 percent, idle_wh 80.0 and ml 89.0.

**Unit cost tells a different story**

```python
months = {"Jan": (10_000, 2_000_000), "Feb": (12_000, 3_000_000), "Mar": (13_000, 2_600_000)}
print({m: round(cost / orders * 1000, 2) for m, (cost, orders) in months.items()})
```

**Output:** {'Jan': 5.0, 'Feb': 4.0, 'Mar': 5.0}. The total rises each month, while efficiency improved in February and fell back in March.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Cloud budgets | AWS Budgets | Cloud Billing budgets |
| Audit logs | CloudTrail | Cloud Audit Logs |
| Keys | KMS | Cloud KMS |

## Examples

**Python: least-privilege check**

```python
allowed = {"analyst": {"SELECT"}, "engineer": {"SELECT", "MODIFY"}}
requested = {"analyst": {"SELECT", "MODIFY"}, "engineer": {"SELECT"}}
print({role: sorted(requested[role] - allowed[role]) for role in requested})
```

**Output:** {'analyst': ['MODIFY'], 'engineer': []}

**SQL: summarize invented usage**

```sql
CREATE TABLE usage AS SELECT * FROM (VALUES ('sales', 'jobs', 20), ('sales', 'sql', 10), ('finance', 'sql', 5)) AS t(team, workload, cost);
SELECT team, SUM(cost) AS cost FROM usage GROUP BY team ORDER BY cost DESC;
```

**Result:** sales 30, finance 5

**SQL: find unattributed usage**

```sql
INSERT INTO usage VALUES (NULL, 'jobs', 15);
SELECT SUM(CASE WHEN team IS NULL THEN cost ELSE 0 END) * 100.0 / SUM(cost) AS unattributed_pct FROM usage;
```

**Result:** 30.0

**Python: budget alert**

```python
budget, spent = 100, 82
print("investigate" if spent / budget >= 0.8 else "ok")
```

**Output:** investigate

**Databricks SQL: explore billed usage where permitted**

```text
SELECT usage_date, sku_name, SUM(usage_quantity) AS quantity
FROM system.billing.usage
GROUP BY usage_date, sku_name
ORDER BY usage_date DESC;
```

## Common Pitfalls

- Granting workspace administration for data access
- Sharing personal tokens
- Looking only at platform charges
- Stopping critical compute without an owner

## Interview Questions

**1. How do you secure a data platform?**

Use managed identities, groups, least privilege, governed data, secrets, network controls and audit.

**2. How do you reduce cost?**

Attribute usage, remove waste, choose suitable compute and optimize major work.

**3. Why use tags?**

To connect usage with teams, projects and owners.

## Interview Answers in Depth

**How would you secure a Databricks platform?**

**Strong answer:** Single sign-on and group sync, service principals, Unity Catalog with least privilege, no direct storage access, private network and egress control, compute policies, managed secrets or federation, audit tables with alerts, everything as code, and regular access review.

**Follow-up: the biggest practical risk?** Users with direct storage or broad interactive production rights.

**The Databricks bill grew 60 percent. What do you do?**

**Strong answer:** Split by product, job, warehouse and tag, compare with last month and with business volume. Check idle time, frequency, all-purpose use, regressions and new workloads. Fix the top few, add limits and unit cost tracking, and report expected and real saving.

**Trap:** cutting cluster sizes everywhere.

**Is secret redaction enough?**

**Strong answer:** No, whoever can read a secret can transform and print it. Protection is restricting who can read it, short lifetime and audit.

## Links

- Access Control: RBAC and ABAC
- Cloud Cost Basics and FinOps
