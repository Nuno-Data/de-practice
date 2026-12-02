# Operations, Monitoring and Consumer Lag

## Summary

Operate Kafka through **availability, replication, capacity, security and consumer progress**. Lag needs context: message count alone does not show user impact.

## Key Concepts

| Signal | Why it matters |
|---|---|
| Offline partitions | Data unavailable |
| Under-replicated partitions | Reduced durability |
| Consumer lag | Work waiting |
| Time lag | Age of waiting work |
| Produce and fetch latency | Client experience |
| Disk and network | Capacity |
| Rebalances and errors | Stability |

- Security includes encryption, authentication, authorization and quotas
- Test broker loss, zone loss, replay and credential rotation
- Kafka 4 upgrades require KRaft and compatible clients

## AWS and GCP

| Need | AWS MSK | GCP Managed Service for Apache Kafka |
|---|---|---|
| Metrics | CloudWatch | Cloud Monitoring |
| Logs | CloudWatch, S3 or supported targets | Cloud Logging |
| Access | IAM, SASL or mTLS where supported | IAM and supported Kafka authentication |
| Cost controls | Budgets and capacity review | Budgets and capacity review |

## Examples

**Python: calculate count and time lag**

```python
latest, committed = 1_200, 900
oldest_waiting, now = 1_000, 1_090
print(latest - committed, now - oldest_waiting)
```

**Output:** 300 records and 90 seconds

**Python: estimate catch-up time**

```python
backlog, arrival_rate, processing_rate = 60_000, 100, 300
print(backlog / (processing_rate - arrival_rate))
```

**Output:** 300.0 seconds if rates remain stable

**Python: detect growing lag**

```python
samples = [100, 150, 210, 300]
growing = all(after > before for before, after in zip(samples, samples[1:]))
print(growing, samples[-1] - samples[0])
```

**Output:** True 200

**Python: prioritize alerts**

```python
def severity(offline, below_minimum, under_replicated):
    if offline or below_minimum:
        return "critical"
    return "warning" if under_replicated else "ok"

print(severity(0, 1, 3), severity(0, 0, 2), severity(0, 0, 0))
```

**Output:** critical warning ok

**Python: estimate disk with headroom**

```python
replicated_gb, brokers, maximum_usage = 3000, 3, 0.7
print(round(replicated_gb / brokers / maximum_usage))
```

**Output:** 1429 GB per broker before uneven placement and other overhead

**SQL: find stuck partitions**

```sql
CREATE TABLE lag_samples (partition_id INTEGER, sampled_at INTEGER, committed INTEGER, latest INTEGER);
INSERT INTO lag_samples VALUES (0, 1, 100, 110), (0, 2, 100, 130), (1, 1, 50, 60), (1, 2, 65, 70);
SELECT partition_id FROM (
    SELECT *, LAG(committed) OVER (PARTITION BY partition_id ORDER BY sampled_at) AS previous
    FROM lag_samples
) AS x WHERE sampled_at = 2 AND committed = previous AND latest > committed;
```

**Result:** 0

**Inspect a cluster**

```text
kafka-topics.sh --bootstrap-server broker:9092 --describe --under-replicated-partitions
kafka-consumer-groups.sh --bootstrap-server broker:9092 --describe --group orders-loader
```

**Lag checklist**

1. Is producer traffic unusually high?
1. Is one partition skewed or stuck?
1. Did a deployment or rebalance change processing?
1. Is the target slow?
1. Will retention expire before recovery?
1. Is it safe to add consumers or capacity?

## Common Pitfalls

- Alerting on one fixed lag count for every topic
- Adding consumers beyond useful partitions
- Letting retention expire during an outage
- Giving applications cluster-wide permissions

## Interview Questions

**1. How do you investigate lag?**

Compare arrival and processing rates, inspect partitions, rebalances, targets and changes.

**2. Count lag or time lag?**

Count shows records waiting. Time shows how old the waiting work is.

**3. What Kafka alerts are critical?**

Examples are offline partitions, insufficient ISR, capacity risk and user-impacting delay.

## Links

- Monitoring, Alerting and SLAs
- Design: Real-Time Event Pipeline
