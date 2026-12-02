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

## Links

- Monitoring, Alerting and SLAs
- Certifications
