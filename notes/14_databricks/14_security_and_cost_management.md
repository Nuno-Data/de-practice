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

## Links

- Access Control: RBAC and ABAC
- Cloud Cost Basics and FinOps
