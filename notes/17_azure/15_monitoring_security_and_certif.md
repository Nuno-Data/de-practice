# Monitoring, Security and Certification

## Summary

Operate Azure data systems with **Azure Monitor, Log Analytics, Key Vault, Defender for Cloud and Policy**. Certifications organize learning, and projects prove it.

## Key Concepts

| Need | Azure service |
|---|---|
| Metrics and alerts | Azure Monitor |
| Log queries | Log Analytics with KQL |
| Application traces | Application Insights |
| Control plane audit | Activity log |
| Service logs | Diagnostic settings, must be enabled |
| Keys and secrets | Key Vault |
| Security posture | Microsoft Defender for Cloud |
| Threat detection (SIEM) | Microsoft Sentinel |

**Certifications checked on 2026-12-03**

| Exam | Topics |
|---|---|
| DP-700 Fabric Data Engineer Associate | Three domains of 30 to 35% each: manage, ingest and transform, monitor and optimize |
| DP-750 Azure Databricks Data Engineer Associate | Environment 15 to 20%, Unity Catalog 15 to 20%, prepare and process 30 to 35%, deploy and maintain 30 to 35% |
| DP-203 Azure Data Engineer Associate | Retired on 31 March 2025 |

- Associate certifications are renewed every year by a free online assessment

## Deep Dive

**Signals**

Metrics are numbers, cheap, near real time, kept 93 days for platform metrics. Logs are records in Log Analytics, flexible and paid by ingestion. Traces follow one request. The activity log records control operations, kept 90 days unless exported. Resource logs need a diagnostic setting for each resource: without it there is no evidence after an incident. Enforce with policy DeployIfNotExists.

**What to monitor in a data platform**

Four levels. Platform: quota, throttling, failed starts, capacity. Pipeline: success, duration, retries. Data: freshness, volume, schema, quality. Business: report available at 8. Alert mostly on the last two. A pipeline may be green with empty data. Say this in an interview.

**Alerts that work**

Metric alerts are fast, log alerts run by schedule. Action groups send to email, Teams, webhook or a runbook. An alert needs owner, severity, text with what to do, and a link. Dynamic thresholds help with daily patterns. Review monthly: delete alerts that nobody acted on. Alert processing rules silence during maintenance.

**KQL in two minutes**

Table, then pipes: where, extend, summarize by bin(TimeGenerated, 1h), join, order. Filter on time first, because it limits the data scanned. Example question: failures by pipeline for the last day compared with the week before.

**Log cost**

Analytics tier is full featured and expensive, Basic and Auxiliary tiers are cheaper with limited query, archive for long retention. Do not send debug logs and all storage reads to Analytics. Commitment tiers reduce price. Use data collection rules to filter. Daily cap is an emergency brake, which also blinds you.

**Key Vault**

RBAC model rather than old access policies, private endpoint, soft delete and purge protection, rotation with an Event Grid notice, one vault for each application and environment. References in application settings avoid copies. Cache secrets, as there are request limits. Customer-managed keys: if the key is disabled, storage or the database stops working, so alert and protect them.

**Security baseline**

Identity: MFA, PIM, managed identities. Network: private endpoints, no public access. Data: encryption, labels, least privilege. Detect: Defender plans for storage and databases, Sentinel for correlation. Recover: backups in a separate boundary, restore test. Policy: prevents regress. Arrange your answer in this order and it is complete.

**Incident in the first hour**

Confirm impact, inform, stop damage (pause the pipeline, revoke the identity), find the cause with activity and sign-in logs, repair, verify data, write a blameless review. Keep the evidence before deleting anything.

**Certifications in plain words**

DP-700: Fabric data engineer, three equal domains. DP-750: Azure Databricks data engineer, new in 2026 and in beta in March, with the certification page updated in October 2026. DP-203 is retired since 31 March 2025: do not list it as a plan. Foundations: DP-900 and AZ-900. If you target companies with Databricks on Azure take DP-750 or a Databricks exam, if companies with Power BI and Fabric DP-700. A certificate opens the door, and a project with tests, cost, security and a recovery story gets the offer.

**Availability and freshness together**

```python
checks = [("ok", 10), ("ok", 12), ("ok", 400), ("failed", 10), ("ok", 11)]
ran = sum(s == "ok" for s, _ in checks) / len(checks)
useful = sum(s == "ok" and rows_ok for s, rows_ok in [(s, age <= 60) for s, age in checks]) / len(checks)
print(round(ran * 100), round(useful * 100))
```

**Output:** 80 60. Jobs were green 80 percent of the time, but data was good and fresh only 60 percent.

**Error budget**

```python
slo, periods = 0.98, 30 * 24
budget = round((1 - slo) * periods, 1)
print(budget, round(budget - 9, 1))
```

**Output:** 14.4 5.4. With 98 percent hourly freshness in a month 14.4 hours may fail, and after 9 failed hours 5.4 remain.

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| Monitoring | Azure Monitor | CloudWatch | Cloud Monitoring |
| Audit | Activity log | CloudTrail | Cloud Audit Logs |
| Secrets | Key Vault | Secrets Manager, KMS | Secret Manager, Cloud KMS |
| Certification | DP-700, DP-750 | Data Engineer Associate | Professional Data Engineer |

## Examples

**SQL: late or failed pipelines**

```sql
CREATE TABLE runs AS SELECT * FROM (VALUES ('orders', 'Succeeded', 20, 30), ('stock', 'Succeeded', 75, 60), ('prices', 'Failed', 5, 30)) AS t(name, status, age_min, limit_min);
SELECT name FROM runs WHERE status <> 'Succeeded' OR age_min > limit_min ORDER BY name;
```

**Result:** prices and stock

**Python: study hours by weight**

```python
weights = {"environment": 17.5, "governance": 17.5, "process": 32.5, "deploy": 32.5}
print({k: round(40 * v / 100, 1) for k, v in weights.items()})
```

**Output:** environment 7.0, governance 7.0, process 13.0 and deploy 13.0 hours in a 40-hour plan for DP-750, using the middle of each range

**Python: alert after two bad checks**

```python
checks = [True, False, True, False, False]
print(any(not a and not b for a, b in zip(checks, checks[1:])))
```

**Output:** True

**KQL: failed Data Factory runs in the last day**

```text
ADFPipelineRun
| where TimeGenerated > ago(1d) and Status == "Failed"
| summarize failures = count() by PipelineName
| order by failures desc
```

## Common Pitfalls

- Diagnostic settings never enabled
- Log retention and volume without limit
- Secrets in application settings
- Studying for DP-203

## Interview Questions

**1. Activity log or diagnostic logs?**

Activity log records control operations on resources. Diagnostic logs record what happens inside a service and must be enabled.

**2. What do you alert on?**

Freshness, failed runs, data quality, throttling, cost, security changes.

**3. Which certification now?**

DP-700 for Fabric, DP-750 for Azure Databricks. DP-203 is retired.

## Interview Answers in Depth

**How do you monitor a data platform on Azure?**

**Strong answer:** Diagnostic settings by policy to Log Analytics, metrics for platform, custom events for freshness and quality, service level objectives for each data product, alerts with owners and runbooks, dashboards, and cost control on logs.

**Follow-up: which alert first?** Data not fresh at the time the business uses it.

**A secret was committed to Git. What now?**

**Strong answer:** Revoke and rotate at once, as deletion from history is not enough. Check sign-in and access logs for use, inform security, then remove, add scanning before commit, and replace the secret by managed identity.

**Trap:** only deleting the file in a new commit.

**Is a certification enough?**

**Strong answer:** No. It shows vocabulary and discipline. I support it with a project that I can explain including failures and cost.

## Links

- Monitoring, Alerting and SLAs
- Certifications
