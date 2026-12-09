# Workload Management and Concurrency

## Summary

Workload management divides limited capacity among users and jobs. Its goal is to protect **critical latency, fairness and cost**.

## Key Concepts

| Control | Purpose |
|---|---|
| Queue or reservation | Assign capacity |
| Priority | Favor important work |
| Concurrency limit | Control simultaneous queries |
| Timeout | Stop excessive work |
| Isolation | Separate workloads |
| Auto scaling | Add temporary capacity |

- More concurrency can make each query slower
- Queue time and execution time are different
- Use limits for exploratory queries

## Deep Dive

**Capacity is shared, so somebody waits**

At 9:00 forty dashboards open, a late ETL job is running, and an analyst starts a three-year scan. Without rules everyone is slow. Workload management decides in advance who waits. The decision is about business, so write it: executive dashboard, then scheduled reports, then loading, then exploration.

**Little's law**

Queries in the system equal arrival rate times average time. If 5 queries per second arrive and each takes 4 seconds, 20 run at once. With room for 8, the queue grows without end. Either make queries faster, reduce arrivals with caching, or add room. With 1 second each, 5 fit easily. Making a query 4 times faster reduces concurrency 4 times, which often beats buying capacity.

**The knee of the curve**

Waiting does not grow evenly. At 50 percent usage a simple queue waits about as long as one service time. At 80 percent about four times, at 90 percent nine times, at 95 percent nineteen. Systems feel fine until suddenly they do not. Plan interactive work for perhaps 60 to 70 percent, and let batch use the rest with lower priority.

**Scale up or out**

One query is slow alone: scale up or tune it. Queries are fast alone and slow together: scale out with more clusters, slots or concurrency scaling. This is the most important distinction on this page. Use the two numbers queue time and execution time from query history to decide.

**Platform controls**

Snowflake: separate warehouses, multi-cluster warehouses for concurrency (Enterprise edition and higher), statement timeout, queue timeout, resource monitors that can suspend. BigQuery: reservations with a baseline and autoscaling, assignments of projects, interactive and batch priority, maximum bytes billed, job and user quotas. Redshift: automatic WLM queues with priority, query monitoring rules, short query acceleration, concurrency scaling, serverless limits. Know one deeply and the equivalents of others.

**Locks are not capacity**

A merge on a table may block or conflict with another merge. More compute does nothing. Symptoms: low CPU and waiting. Remedies: shorter transactions, one writer per table, partition scoped writes, retry on conflict.

**Cost control is workload control**

Default timeout: 30 minutes for exploration, hours only for named jobs. Platform defaults can be long, such as two days for a Snowflake statement. Maximum bytes for a user query. Budget alerts at 50, 80 and 100 percent. Every query tagged by team, job and environment. Without tags you cannot answer who spent it.

**Backfills**

Run them in separate capacity, limited parallelism, at quiet times, newest period first when it helps users. A two-year backfill of 730 days with 730 parallel jobs is an attack on your own platform.

**Measure as users feel**

Percentile 95 of total time per workload, split in queue and execution. Percentage over the goal. Failed and canceled queries. Average hides the pain: ninety quick queries and ten terrible ones have a nice average.

**Fairness**

Strict priority can starve low work forever. Give each class a minimum share, or raise priority with waiting time. If the nightly load never finishes because dashboards always win, tomorrow's dashboards are wrong.

**Waiting near full usage**

```python
def wait_factor(usage):
    return round(usage / (1 - usage), 1)

print({u: wait_factor(u) for u in (0.5, 0.8, 0.9, 0.95)})
```

**Output:** {0.5: 1.0, 0.8: 4.0, 0.9: 9.0, 0.95: 19.0}. A simple one-server model, useful for intuition.

**Up, out, or tune?**

```python
def advise(queue_s, run_s, goal_s, cpu_busy=True):
    if queue_s + run_s <= goal_s:
        return "fine"
    if not cpu_busy:
        return "check locks"
    return "tune or scale up" if run_s > goal_s else "scale out or isolate"

for case in [(1, 40, 10), (25, 4, 10), (0, 3, 10), (2, 30, 10, False)]:
    print(advise(*case))
```

**Output:** tune or scale up, scale out or isolate, fine, check locks, each on its own line

## AWS and GCP

| Need | AWS Redshift | GCP BigQuery |
|---|---|---|
| Capacity allocation | WLM, serverless controls | Reservations and assignments |
| Concurrency | Queues and concurrency scaling where applicable | Slots and job concurrency |
| Query control | Monitoring rules and timeouts | Maximum bytes and timeouts |
| Audit | System views | Jobs views |

## Examples

**Python: queue by priority**

```python
import heapq

queue = []
for order, (priority, name) in enumerate([(2, "report"), (1, "critical"), (2, "explore")]):
    heapq.heappush(queue, (priority, order, name))
print([heapq.heappop(queue)[2] for _ in range(3)])
```

**Output:** ['critical', 'report', 'explore']

**Python: separate queue and run time**

```python
jobs = [(0, 10), (0, 5), (2, 3)]
finish = 0
result = []
for arrived, duration in jobs:
    started = max(arrived, finish)
    finish = started + duration
    result.append((started - arrived, duration, finish - arrived))
print(result)
```

**Output:** waits are 0, 10 and 13.

**SQL: summarize a query history**

```sql
CREATE TABLE queries AS SELECT * FROM (VALUES
    ('bi', 1, 4, 2), ('bi', 20, 5, 1), ('etl', 2, 100, 50)
) AS t(workload, queue_seconds, run_seconds, cost);
SELECT workload, MAX(queue_seconds) AS max_queue, SUM(cost) AS cost FROM queries GROUP BY workload ORDER BY workload;
```

**Result:** bi has a maximum queue of 20 and cost of 3. etl has 2 and 50.

**SQL: find the 95th percentile**

```sql
SELECT workload, QUANTILE_CONT(queue_seconds, 0.95) AS p95_queue
FROM queries GROUP BY workload ORDER BY workload;
```

**Result:** bi is 19.05, and etl is 2.0.

## Common Pitfalls

- Giving every workload the same priority
- Adding compute without checking queues and locks
- Running backfills beside urgent dashboards
- Allowing unlimited exploratory scans

## Interview Questions

**1. How do you protect BI from ETL?**

Separate compute or assign queues, priorities and limits.

**2. Queue time or execution time?**

Queue time waits for capacity. Execution time processes the query.

**3. When should compute scale?**

When measured demand, not inefficient queries alone, exceeds capacity.

## Interview Answers in Depth

**Dashboards are slow every morning. How do you solve it?**

**Strong answer:** I split queue and execution time at that hour by workload. If queued, I isolate ETL from BI, move or speed up late jobs, and add concurrency for that period. If execution is slow, I look at scans, missing summaries and spill. Many dashboards repeat the same queries, so a summary table or cache may remove most arrivals. I confirm with p95 for the next week.

**Follow-up: the budget cannot grow.** Then priorities, earlier finish of loads, caching and query limits.

**Scale up or out?**

**Strong answer:** Up when a single query is too slow and is limited by memory or CPU. Out when queries wait for each other. Neither when they wait for locks or read too much.

**Trap:** choosing a larger size for queueing.

**How do you stop one user from causing a huge bill?**

**Strong answer:** Byte or time limits, a separate capacity for exploration with a cap, required partition filters, tags, budget alerts, and training with a cost estimate before running.

## Links

- Query Optimization Checklist
- Monitoring, Alerting and SLAs
