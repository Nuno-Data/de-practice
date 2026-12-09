# Monitoring, Security and Certification

## Summary

Operate data systems with **metrics, logs, alerts, security and recovery**. Certification can organize learning, but projects prove practical skill.

## Key Concepts

| Need | GCP service |
|---|---|
| Metrics and alerts | Cloud Monitoring |
| Logs | Cloud Logging |
| Traces | Cloud Trace |
| Audit | Cloud Audit Logs |
| Secrets | Secret Manager |
| Keys | Cloud KMS |
| Sensitive data | Sensitive Data Protection |

**Professional Data Engineer exam**

| Area in the checked v4.2 guide | Approximate weight |
|---|---|
| Design data processing systems | 22% |
| Ingest and process data | 25% |
| Store data | 20% |
| Prepare and use data for analysis | 15% |
| Maintain and automate workloads | 18% |

- The certification page checked for these notes described a two-hour exam with 40 to 50 questions
- Confirm the current guide before registering

## Deep Dive

**Monitor the product, then the machines**

Four signals for data: freshness, volume, quality, and cost. For services: latency, traffic, errors, saturation. Start with what users notice: "the sales table is complete by 07:00". Infrastructure metrics explain, they are not the goal.

**SLI, SLO, SLA and error budget**

SLI: measurement, such as the share of days complete by 07:00. SLO: target, 99 percent per quarter. SLA: a contract with consequences. Error budget: with 90 days and 99 percent, less than one day may fail. With 95 percent, 4.5 days. If the budget is used, changes slow down and reliability work comes first. Useful because it makes a discussion numerical.

**Log-based metrics**

Cloud Logging collects, a filter becomes a metric, and alerts follow. Structured JSON logs with run_id, dataset, rows, seconds. Cost of logs: ingestion per GB. A debug loop can produce 2 TB per day. Use exclusion filters and sinks, send audit logs to a separate protected project or bucket with retention lock.

**Audit logs**

Admin Activity logs are always on and free. Data Access logs mostly need to be enabled (BigQuery has them by default) and may be large. For "who read the salary table?" you need them before the event. Say that.

**Alert quality**

Each page is urgent, actionable, and has a runbook. Use multi-window burn rate for services: alert if the error budget burns quickly in one hour and is confirmed in five minutes. For batch: late or missing output. Ten false alarms a week destroy the team's attention.

**Encryption**

Always at rest by Google. Customer-managed keys (CMEK) add control, rotation and the possibility to revoke, plus risk: a disabled key makes the data unavailable, including for backups. Grant the service agent access to the key, in the same location. Customer-supplied or external keys for rare demands.

**Secrets**

Secret Manager with versions. Pin a version in production, rotate, audit access. Never as plain environment text in Terraform state.

**Incident in five steps**

Detect, assess the effect, mitigate (stop the spread, publish a notice, revert), fix, review without blame. For data incidents also: which reports were wrong, between which times, who used them.

**The exam**

Professional Data Engineer tests choices: given constraints (cost, latency, little operation, existing code), choose a service. Method: find the constraint words. "Minimal operational overhead" usually points to serverless. "Existing Spark code" to managed Spark. "Global consistency" to Spanner. "Milliseconds by key" to Bigtable. "Ad hoc SQL" to BigQuery. Eliminate answers that violate one constraint. Study with practice projects, and check the official guide because names and weights change.

**In interviews**

A certificate opens the door, a story opens the job. Prepare three: a failure you diagnosed, a cost you reduced, a design with trade-offs. With numbers.

**Error budget in days**

```python
for slo in (0.99, 0.95):
    print(slo, round(90 * (1 - slo), 1))
```

**Output:** 0.99 0.9, then 0.95 4.5 days of 90

**Burn rate**

```python
def burn(error_share, slo):
    return round(error_share / (1 - slo), 1)

print(burn(0.02, 0.999), burn(0.0005, 0.999))
```

**Output:** 20.0 0.5. At 20 the monthly budget is gone in about 1.5 days. At 0.5 nothing urgent happens.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Monitoring | CloudWatch | Cloud Monitoring |
| Audit | CloudTrail | Cloud Audit Logs |
| Data engineering certification | Data Engineer Associate | Professional Data Engineer |

## Examples

**Python: calculate a service objective**

```python
good, total, target = 994, 1000, 0.99
print(good / total, good / total >= target)
```

**Output:** 0.994 True

**Python: plan study by exam weight**

```python
weights = {"design": 22, "ingest": 25, "store": 20, "use": 15, "operate": 18}
print({area: round(40 * weight / 100, 1) for area, weight in weights.items()})
```

**Output:** a 40-hour plan with 8.8, 10.0, 8.0, 6.0 and 7.2 hours

**SQL: alert when a dataset is stale**

```sql
CREATE TABLE status AS SELECT * FROM (VALUES ('orders', 30, 60), ('customers', 180, 120)) AS t(dataset, age_minutes, limit_minutes);
SELECT dataset FROM status WHERE age_minutes > limit_minutes;
```

**Result:** customers

**Python: redact a log field**

```python
event = {"run_id": "r1", "email": "ana@example.com", "rows": 20}
print({key: "REDACTED" if key == "email" else value for key, value in event.items()})
```

**Output:** run and row data remain, while email is REDACTED.

## Common Pitfalls

- Alerting without an owner
- Logging sensitive records
- Memorizing services without building
- Studying an outdated exam guide

## Interview Questions

**1. What should a data pipeline monitor?**

Freshness, completeness, quality, failures, delay and cost.

**2. How do you investigate access?**

Use audit logs, identities, resources, time and policy changes.

**3. Does certification replace projects?**

No. Projects show decisions, working code and recovery.

## Interview Answers in Depth

**How do you monitor a data platform on GCP?**

**Strong answer:** SLOs for key data products on freshness and completeness, quality checks, structured logs with run IDs, metrics per stage, alerts with runbooks, a dashboard of cost and trends, audit logs in a separate project. Synthetic records test the whole path.

**Follow-up: what would you page for?** User-visible lateness, data loss risk, security events. The rest is a ticket.

**When would you use customer-managed keys?**

**Strong answer:** If regulation or policy requires control and revocation. I plan rotation, access for service agents, location, monitoring, and the danger that losing the key loses the data.

**Trap:** "CMEK is simply more secure".

**A wrong table was published for six hours. What do you do?**

**Strong answer:** Stop publication, restore the last correct version, inform users with times and effect, find cause, add a test before publishing, recompute downstream, review.

## Links

- Monitoring, Alerting and SLAs
- Certifications
