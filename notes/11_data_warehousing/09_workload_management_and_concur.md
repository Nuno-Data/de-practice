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

## Links

- Query Optimization Checklist
- Monitoring, Alerting and SLAs
