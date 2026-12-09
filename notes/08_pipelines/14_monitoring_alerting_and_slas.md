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

## Deep Dive

**Ask what the user would notice**

Nobody calls because a CPU was at 90 percent. They call because the number is old, wrong or missing. So monitor those first: freshness, completeness and correctness. System metrics explain causes. Data metrics detect pain.

**Four layers**

| Layer | Example question |
|---|---|
| Data | Is it fresh, complete, unique, plausible? |
| Pipeline | Did runs succeed, and on time? |
| System | Memory, disk, lag, errors? |
| Business | Does revenue match finance? |

A green pipeline layer with a red data layer is the classic silent failure. A red system layer with green data may not deserve a call at night.

**SLI, SLO and SLA, with an example**

SLI: the percentage of mornings on which sales data was complete and correct by 8:00. SLO: 99 percent over 90 days, an internal target. SLA: a promise to a customer with consequences, usually looser than the SLO. A good SLI measures the user's experience. Job success rate is a poor one, because a job can succeed with empty data.

**Error budgets**

99 percent over 90 days allows about one bad morning. If you have had two, spend effort on reliability before new features. If you have had none for a year, perhaps you are over-engineering or can move faster. It turns an emotional discussion into a shared rule.

**Freshness is subtle**

Time since the last run is not freshness: a run may process nothing. Time since the newest event is better, but quiet periods look like failure, and one bad future timestamp looks like perfect freshness. Combine the newest plausible event, the last successful publication and the expected schedule. A heartbeat event through the entire path measures true end-to-end delay.

**Completeness and volume**

Compare with a baseline that understands weekdays and holidays. A simple rule: compare with the median of the last several same weekdays and allow a range from their variation. Totals can hide problems: overall volume is normal while one country sends nothing. Check by important segments.

**Distribution and meaning**

Null rate, distinct values, share per category, minimum, maximum, median. A new status value, or a median 100 times higher, shows a change of meaning that no schema check can see. Start with the columns that drive decisions, because checking everything creates noise.

**Alert design**

Each alert should name an owner, the impact, the evidence and the first action. Page for user impact that needs action now. Send a ticket for what can wait. Put the rest on a dashboard. Alert on the symptom once, with the causes attached: if the source is late, do not send 40 alerts for 40 downstream tables. Review alerts monthly, and delete those that nobody acted on.

**Alert early**

A deadline at 8:00 with a normal duration of 90 minutes means that not having started by 6:15 is already a problem. Alerting on predicted misses gives time to act.

**Runbooks and incidents**

A runbook states how to confirm, whom it affects, how to pause publication, how to recover, how to verify and whom to inform. During an incident: assess impact, communicate, stop the harm, restore, then find the cause. Afterwards, write what happened without blame, and improve detection as well as prevention. Two useful measurements are time to detect and time to recover.

**Cost is also a signal**

Bytes processed, compute hours and storage per pipeline, with an owner. A query that suddenly costs 10 times more is often a correctness bug too, such as a lost join condition or missing partition filter.

**Trust**

Show users the state: last updated, quality status, known issues. A dashboard that says data is from yesterday because a check failed builds more trust than one that silently shows wrong data.

**Predict a missed deadline**

```python
def status(now, deadline, typical, worst, started, progress):
    remaining = worst if not started else typical * (1 - progress)
    return "page" if now + remaining > deadline else "ok"

print(status(360, 480, 90, 130, False, 0), status(300, 480, 90, 130, False, 0), status(450, 480, 90, 130, True, 0.5))
```

**Output:** page ok page. Minutes after midnight: not started at 6:00 is already risky, at 5:00 it is fine, and half done at 7:30 will be late.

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

## Interview Answers in Depth

**How do you monitor a data pipeline?**

**Strong answer:** From the user's view: freshness, completeness, correctness, then pipeline runs and durations, then system health and cost. I define SLIs and targets for important datasets, check by segments and distributions, and alert with owners and runbooks. I alert on predicted misses and group symptoms by cause.

**Trap:** listing tools or only job failures.

**Everything is green but the report is wrong. How could monitoring have caught it?**

**Strong answer:** With reconciliation against an independent source, distribution and segment checks, key uniqueness, and business totals. I would find which of these would have failed, add it, and check whether similar datasets have the same gap.

**How do you reduce alert fatigue?**

**Strong answer:** I measure how many alerts led to action. I remove or downgrade the others, alert on user impact, group dependent failures, use baselines instead of fixed limits, and require an owner and runbook. I review regularly, and I fix recurring causes instead of silencing them.

**Define an SLA for a daily sales table.**

**Strong answer:** I ask which decision it supports. For example: complete and reconciled within 0.1 percent by 8:00 on business days, 99 percent of the days per quarter, with a status notice by 7:30 if at risk. I set a stricter internal SLO, measure it automatically, and agree on what happens when it is missed.

## Links

- Data Observability
- What Orchestration Solves
