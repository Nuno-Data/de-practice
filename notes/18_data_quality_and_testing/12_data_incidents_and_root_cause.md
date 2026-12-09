# Data Incidents and Root Cause Analysis

## Summary

A data incident is **bad, late or missing data that affects users**. Handle it like a software incident: detect, assess, communicate, contain, fix, recover the data, and learn with a blameless review.

## Key Concepts

| Step | Action |
|---|---|
| Detect | Alert, test or user report |
| Triage | Severity by impact and urgency |
| Communicate | Tell affected users, status updates |
| Contain | Stop publishing bad data, pause jobs |
| Fix | Repair the cause |
| Recover | Backfill and correct downstream data |
| Review | Timeline, cause, actions with owners |

- Severity depends on business impact, not on technical difficulty
- Five whys and timelines find the cause behind the trigger
- Track time to detect and time to resolve

## Deep Dive

**What counts as an incident**

Any situation where data that users rely on is wrong, late or missing, or exposed to the wrong people. Declare incidents early and generously. A declared incident gets a lead, a channel and a timeline. An undeclared one becomes three people fixing different things in private messages while users find errors themselves.

**Roles**

Incident lead: coordinates and decides, does not necessarily fix. Communicator: updates users and stakeholders on a fixed rhythm. Responders: investigate and fix. In small teams one person has several roles, but the coordination task must be explicit. For security incidents involving personal data, involve security and privacy teams immediately, because legal deadlines may apply, such as 72 hours under GDPR for notifying the authority.

**Triage and severity**

Ask: who is affected, what decisions or money depend on it, is it getting worse, is there a deadline (month-end close, regulatory report). Severity drives response: SEV1 means immediate work and frequent updates, SEV3 means next working day. Write the definitions down before you need them.

**Containment first**

Stop the damage before finding the cause. Pause the publishing job, mark the dashboard as under investigation, revert to the last good table version with time travel, disable an export to partners. Containment can take minutes, while the fix can take days. Candidates who jump to debugging miss this step.

**Finding the cause**

Establish the timeline: when did metrics first change, using stored profiles and test history. List changes around that time: code deploys, source schema changes, configuration, infrastructure, upstream incidents. Use lineage to walk upstream to the first bad asset. Compare a bad and a good period on the same query. Form a hypothesis and test it with data, not opinion.

**Trigger and root cause**

The trigger is what happened: a source sent amounts in cents. The root cause is why it caused damage: no contract on units, no range test, and no alert on the sum. Five whys helps, but stop at causes you can change. Usually there are several contributing factors, and the fix includes each.

**Recovery of data**

Fixing the pipeline is half. Then correct the data: backfill affected partitions with the fixed code, restore from history where possible, recompute downstream tables in dependency order, and verify with reconciliation. Inform consumers who may have exported or acted on wrong data, such as finance or partners. Idempotent, parameterized pipelines make this routine instead of heroic.

**Communication**

First message fast, even with little information: what is affected, what users should do (do not use report X), when the next update comes. Then regular updates. Final message: what happened, what was corrected, what changes. Honest communication preserves trust better than silent fixes.

**Blameless review**

Within days, write: summary, impact with numbers, timeline, root cause and contributing factors, what went well, what went badly, and actions with owners and dates. Blameless means assuming people acted reasonably with what they knew. It surfaces real causes because nobody hides facts. Track actions to completion: an unfinished action list predicts the next incident.

**Metrics**

Number of incidents by severity, time to detect, time to resolve, share detected by monitoring versus by users. The goal over time: detected by you before users, and shorter resolution.

**Backfill in dependency order**

```python
deps = {"stg.orders": [], "fct.sales": ["stg.orders"], "agg.daily": ["fct.sales"], "dash.export": ["agg.daily", "fct.sales"]}
done, order = set(), []

def run(node):
    for d in deps[node]:
        if d not in done:
            run(d)
    if node not in done:
        done.add(node)
        order.append(node)

for n in deps:
    run(n)
print(order)
```

**Output:** ['stg.orders', 'fct.sales', 'agg.daily', 'dash.export']

**Detected by users or by monitoring**

```sql
CREATE TABLE incidents AS SELECT * FROM (VALUES (1, 'user', 9.0), (2, 'monitor', 0.5), (3, 'monitor', 1.0), (4, 'user', 30.0)) AS t(id, detected_by, hours_to_detect);
SELECT detected_by, COUNT(*) AS n, AVG(hours_to_detect) AS avg_hours FROM incidents GROUP BY detected_by ORDER BY detected_by;
```

**Result:** monitor 2 at 0.75 hours, user 2 at 19.5 hours. Users finding problems is the costly path.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Incident tooling | Systems Manager Incident Manager | Cloud Monitoring incidents |
| Audit of changes | CloudTrail | Cloud Audit Logs |
| Data recovery | S3 versioning, Redshift snapshots | Cloud Storage versions, BigQuery time travel |

## Examples

**Python: severity from impact**

```python
def severity(users, financial, regulatory):
    if regulatory or financial:
        return "SEV1"
    return "SEV2" if users > 50 else "SEV3"

print(severity(200, False, False), severity(3, True, False), severity(10, False, False))
```

**Output:** SEV2 SEV1 SEV3

**SQL: find when the problem started**

```sql
CREATE TABLE loads AS SELECT * FROM (VALUES ('2026-12-01', 0.2), ('2026-12-02', 0.3), ('2026-12-03', 18.5), ('2026-12-04', 19.0)) AS t(day, null_pct);
SELECT MIN(day) AS first_bad FROM loads WHERE null_pct > 5;
```

**Result:** 2026-12-03. Then look at what changed that day.

**Python: detection and resolution times**

```python
from datetime import datetime as dt

start, detected, resolved = dt(2026, 12, 3, 2, 0), dt(2026, 12, 3, 9, 30), dt(2026, 12, 3, 13, 0)
print((detected - start).seconds / 3600, (resolved - detected).seconds / 3600)
```

**Output:** 7.5 3.5 hours. Detection was the slow part.

## Common Pitfalls

- Fixing silently without telling users
- Repairing the pipeline but not the bad data already published
- Blaming a person instead of the process
- Actions from the review without owners or dates

## Interview Questions

**1. Walk through a data incident.**

Detect, assess impact, inform, stop bad data, fix the cause, backfill, verify, review and prevent.

**2. What is a blameless review?**

A review that looks for process and system causes, so people share facts openly.

**3. How do you prevent the same incident?**

A test or contract for that failure, better alerts, and a change in the process that allowed it.

## Interview Answers in Depth

**A VP says the revenue dashboard is wrong before a board meeting. What do you do?**

**Strong answer:** Acknowledge immediately and declare an incident. Check the dashboard against the source for the period to confirm and size the error. Contain: if wrong, mark it and give the last verified numbers. Find the cause through tests, recent changes and lineage, fix and backfill, verify by reconciliation, inform the VP with the corrected numbers, and run a blameless review with prevention actions.

**Follow-up: what if you cannot fix it in time?** Give verified numbers from the source with a clear note, rather than a fast unverified fix.

**What is the difference between the trigger and the root cause?**

**Strong answer:** The trigger is the event that started the incident. The root cause is the weakness that let it cause harm, such as a missing check or contract.

**Trap:** stopping at "the source sent bad data".

**How do you measure improvement in data reliability?**

**Strong answer:** Incidents by severity, time to detect and resolve, share found by monitoring before users, and completed review actions.

## Links

- Backfills
- Data Observability
