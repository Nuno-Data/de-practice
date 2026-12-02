# Monitoring, Security and Certification

## Summary

Operate AWS data systems with **metrics, logs, audit, recovery and cost controls**. Use certification to organize knowledge and projects to prove it.

## Key Concepts

| Need | AWS service |
|---|---|
| Metrics, logs and alarms | CloudWatch |
| API audit | CloudTrail |
| Configuration history | AWS Config |
| Secrets | Secrets Manager |
| Keys | KMS |
| Sensitive S3 data | Macie |
| Threat findings | GuardDuty |

**Data Engineer Associate exam guide checked**

| Domain | Weight |
|---|---|
| Data ingestion and transformation | 34% |
| Data store management | 26% |
| Data operations and support | 22% |
| Data security and governance | 18% |

- The checked passing score was 720 on a scale from 100 to 1,000
- Confirm the current guide before registering

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Monitoring | CloudWatch | Cloud Monitoring |
| Audit | CloudTrail | Cloud Audit Logs |
| Certification | Data Engineer Associate | Professional Data Engineer |

## Examples

**Python: study plan from the checked weights**

```python
weights = {"ingest": 34, "store": 26, "operate": 22, "secure": 18}
print({name: round(50 * weight / 100, 1) for name, weight in weights.items()})
```

**Output:** 17.0, 13.0, 11.0 and 9.0 hours in a 50-hour plan

**SQL: find actionable pipeline failures**

```sql
CREATE TABLE runs AS SELECT * FROM (VALUES ('orders', true, 20, 30), ('customers', true, 90, 60), ('sales', false, 10, 30)) AS t(name, correct, delay, limit_minutes);
SELECT name FROM runs WHERE NOT correct OR delay > limit_minutes ORDER BY name;
```

**Result:** customers and sales

**Python: alarm after repeated breaches**

```python
values, limit = [1, 8, 9, 2], 5
print(any(all(value > limit for value in values[i:i + 2]) for i in range(len(values) - 1)))
```

**Output:** True

**Python: remove sensitive log values**

```python
event = {"run_id": "r1", "token": "secret-value", "rows": 20}
print({key: "REDACTED" if key == "token" else value for key, value in event.items()})
```

**Output:** the token is REDACTED, while other values remain.

## Common Pitfalls

- Alerting on every retry
- Sending secrets to logs
- Studying an old exam guide
- Having no tested restore

## Interview Questions

**1. CloudWatch or CloudTrail?**

CloudWatch covers operational telemetry. CloudTrail records supported API activity.

**2. What should pipeline alerts cover?**

User-impacting correctness, freshness, failure, delay and cost.

**3. How do you prove AWS skill?**

Build, secure, test, operate and explain small complete projects.

## Links

- Monitoring, Alerting and SLAs
- Certifications
