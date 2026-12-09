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

## Deep Dive

**Begin with the user's question**

Is the data fresh and complete? Everything else is a cause. Alert on the age of the newest processed event compared with its promise. CPU and lag numbers help to find why.

**Lag in records and in time**

A lag of 100,000 records is 10 seconds at 10,000 per second and a day for a small topic. Time lag, the age of the oldest unprocessed record, is comparable across topics. Also look at the trend: constant lag means you keep up with a delay, growing lag means that you will never finish.

**Will I lose data?**

The important prediction: time lag approaching retention. If the oldest unread record is 5 days old and retention is 7, and lag grows 12 hours per day, data loss begins in 4 days. Alert on this ratio long before. That is better than any threshold of records.

**Lag per partition**

A total of 1 million may be one partition with everything: a hot key, a poison record, or a stuck consumer. Average values hide it.

**The four causes of growing lag**

Arrival rose, processing slowed, capacity fell, or it is stopped. Look at input rate, processing time per record, number of active members and rebalances, errors. In this order you find most cases within minutes. Then: scaling consumers helps only up to the number of partitions and if the target can take it.

**Broker health**

Offline partitions mean unavailability: page immediately. Under-minimum partitions block safe writes: page. Under-replicated for long: act today. Request latency at the 99th percentile, request handler idle time, disk use and network show capacity. Plan for disk at 60 to 70 percent, because rebuilding and peaks need room.

**A full disk**

One of the worst events: the broker stops. Causes are a retention that is too long, a topic without limits, a producer out of control, compaction stopped. Prevention: quotas for clients, alerts with a forecast, retention by size too. Do not delete files by hand.

**Quotas and neighbors**

One test consumer that reads from the beginning can saturate the network and push fresh data out of the cache, so everyone becomes slow. Set quotas per client and separate critical workloads.

**Security in practice**

TLS, authentication per application, access lists by least privilege, no wildcard groups, rotation that was practiced, audit. A shared user for all applications makes both lag investigation and revocation impossible.

**Upgrades**

Rolling, one broker at a time, waiting until no partitions are under-replicated before the next. Check client compatibility: Kafka 4 removed support for very old protocols. Use the feature level after all brokers run the new version. Know how to go back, and after which step you no longer can.

**Runbooks**

For every page: what it means for users, first three commands, how to mitigate, who to call. For a consumer behind: confirm the cause, scale or fix, consider skipping or sampling if the business agrees, extend retention temporarily to win time. The last one is an excellent emergency measure that many forget.

**Practice failure**

Stop a broker, a zone, a consumer. Let a credential expire. Replay a day. Measure the real time. What was never tested does not work.

**Synthetic events**

Send a marked event every minute through the complete path and measure arrival. It detects failures where there is no business traffic, and measures true end-to-end latency.

**When will data be lost?**

```python
def hours_until_loss(age_h, retention_h, growth_per_hour):
    return None if growth_per_hour <= 0 else round((retention_h - age_h) / growth_per_hour, 1)

print(hours_until_loss(120, 168, 0.5), hours_until_loss(120, 168, -0.2))
```

**Output:** 96.0 None. In the first case four days remain, in the second the consumer is catching up.

**Total hides one partition**

```python
lag = {0: 120, 1: 95, 2: 998_000, 3: 110}
total = sum(lag.values())
print(total, max(lag, key=lag.get), round(max(lag.values()) / total, 3))
```

**Output:** 998325 2 1.0. Practically all the lag is in partition 2.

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

## Interview Answers in Depth

**Consumer lag is growing. Walk me through it.**

**Strong answer:** I check the effect on users and the time until retention. Then per partition: one or all. Input rate, processing time, errors, rebalances, target latency, recent deployments. I mitigate by fixing the slow step, adding members up to partitions, or extending retention to gain time. Afterwards I add a time-based alert and a capacity margin.

**Trap:** adding consumers beyond the number of partitions.

**What would you alert on for Kafka?**

**Strong answer:** Pages: offline partitions, under minimum ISR, end-to-end freshness violated, risk of loss by retention. Tickets: prolonged under-replication, disk forecast, rising error or rebalance rate, certificate expiry. Everything has a runbook and an owner.

**How do you plan capacity?**

**Strong answer:** From peak throughput, replication, retention, number of consumers, failure of one zone and catch-up. I calculate disk, network in and out, and test with realistic batches. I keep reserve for a lost broker.

**Follow-up: what is often forgotten?** Network: with replication 3 and four consumer groups, every byte written leaves brokers about six times.

## Links

- Monitoring, Alerting and SLAs
- Design: Real-Time Event Pipeline
