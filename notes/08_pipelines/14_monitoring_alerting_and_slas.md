# Monitoring, Alerting and SLAs

## Summary

Monitoring should show whether data is **fresh, complete, correct and affordable**, not only whether a process is running. Alerts should lead to a useful action.

## Key Concepts

| Signal | Example |
|---|---|
| Freshness | Age of latest successful data |
| Volume | Expected and actual rows |
| Quality | Failed rules |
| Reliability | Successful runs |
| Performance | Runtime and lag |
| Cost | Compute and bytes processed |

- **SLI:** measured indicator
- **SLO:** internal target
- **SLA:** agreement with consequences or formal expectations
- A **runbook** explains diagnosis and recovery

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Metrics and alerts | CloudWatch | Cloud Monitoring |
| Logs | CloudWatch Logs | Cloud Logging |
| Tracing | X-Ray | Cloud Trace |
| Cost alerts | AWS Budgets | Cloud Billing budgets |

## Examples

**SQL: check freshness**

```sql
CREATE TABLE dataset_status (dataset TEXT, latest_at TEXT, limit_minutes INTEGER);
INSERT INTO dataset_status VALUES ('orders', '2026-01-01 08:30:00', 60), ('customers', '2026-01-01 06:00:00', 120);
SELECT dataset,
    CAST(ROUND((JULIANDAY('2026-01-01 09:00:00') - JULIANDAY(latest_at)) * 1440) AS INTEGER) AS age_minutes,
    ROUND((JULIANDAY('2026-01-01 09:00:00') - JULIANDAY(latest_at)) * 1440) <= limit_minutes AS fresh
FROM dataset_status ORDER BY dataset;
```

**Result:** customers is 180 minutes old and stale. orders is 30 minutes old and fresh.

**Python: detect unusual volume**

```python
from statistics import median

history, today = [100, 105, 98, 102, 99], 60
center = median(history)
deviation = median(abs(value - center) for value in history)
print(center, deviation, abs(today - center) > 5 * max(deviation, 1))
```

**Output:** 100 2 True. Seasonal data needs a comparable baseline.

**SQL: calculate reliability**

```sql
CREATE TABLE runs (run_id INTEGER, on_time INTEGER, correct INTEGER);
INSERT INTO runs VALUES (1, 1, 1), (2, 1, 1), (3, 0, 1), (4, 1, 0);
SELECT 100.0 * SUM(CASE WHEN on_time = 1 AND correct = 1 THEN 1 ELSE 0 END) / COUNT(*) AS sli FROM runs;
```

**Result:** 50.0

**Python: calculate an error budget**

```python
slo, opportunities, failures = 0.99, 1000, 4
allowed = round(opportunities * (1 - slo))
print(allowed, allowed - failures)
```

**Output:** 10 allowed failures, with 6 remaining

**Python: avoid repeated alerts**

```python
states = [("orders", "bad"), ("orders", "bad"), ("orders", "good"), ("orders", "bad")]
previous, alerts = {}, []
for dataset, state in states:
    if state == "bad" and previous.get(dataset) != "bad":
        alerts.append(dataset)
    previous[dataset] = state
print(alerts)
```

**Output:** ['orders', 'orders']. Alerts occur when the state becomes bad.

**Runbook questions**

1. What changed, and who is affected?
1. What was the last correct run?
1. Is the source, pipeline or target failing?
1. Can publication be paused?
1. How is the fix verified?

## Common Pitfalls

- Monitoring only job success
- Alerting on every retry
- Having no owner or runbook
- Setting SLAs without measuring current performance

## Interview Questions

**1. SLI, SLO or SLA?**

An SLI is measured, an SLO is a target, and an SLA is an agreement.

**2. What would you alert on?**

User-impacting freshness, quality, failure and lag that require action.

**3. How do you reduce alert noise?**

Group events, use meaningful thresholds, alert on state changes and review usefulness.

## Links

- Data Observability
- What Orchestration Solves
