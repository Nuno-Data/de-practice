# Capacity and Cost Estimation

## Summary

Back-of-the-envelope estimates show the **order of magnitude**: events per second, bytes per day, storage per year, partitions and workers needed, and rough cost. Round numbers aggressively; being within a factor of two is enough to choose a design.

## Key Concepts

| Quantity | How to estimate |
|---|---|
| Events per second | Daily events divided by 86,400, then times a peak factor (often 3 to 10) |
| Bytes per day | Events per day times average event size |
| Stored size | Raw size divided by compression (Parquet often 3 to 10 times smaller than JSON) |
| Storage per year | Daily stored size times 365 times replicas or versions |
| Partitions | Peak throughput divided by throughput per partition |
| Workers | Data per run divided by throughput per worker, with headroom |

**Useful numbers**

- 1 day = 86,400 seconds, roughly 100,000
- 1 million events a day is about 12 per second on average
- 1 KB times 1 billion = 1 TB
- Plan for growth: estimate for 2 to 3 years

**Cost drivers**

- Storage is usually cheap, compute and scanning are usually expensive
- Data transfer between regions and out of the cloud costs money
- Always-on clusters cost money while idle

## Deep Dive

**Why estimate at all**

Estimates decide the architecture class. 10 GB a day fits on one machine; 10 TB a day needs distributed storage and processing; 100,000 events per second needs a partitioned log and parallel consumers. They also expose cost early: a design scanning a 50 TB table every five minutes is unaffordable whatever the technology. Interviewers want to see you reason with numbers, round confidently, and state assumptions.

**The basic chain**

Start from business numbers: users, actions per user per day, devices, transactions. Multiply to events per day. Divide by 86,400 (round to 100,000) for average per second; multiply by a peak factor (3 to 10, higher for consumer apps with daily peaks or campaigns). Multiply events by size for bytes; JSON events often are 0.5 to 2 KB. Columnar formats with compression typically shrink JSON by 5 to 10 times. Multiply by retention and copies (raw plus curated plus replicas) for storage.

**Compute estimates**

For batch: data per run divided by throughput per core gives core-hours. Rough planning numbers: one core processes tens to a few hundred MB per second for simple scans of columnar data, much less for heavy joins or Python UDFs. For streaming: peak events per second divided by events per second one consumer or task can process, plus headroom. For warehouses: data scanned per query times queries per day, which drives on-demand costs.

**Kafka and partition sizing**

Partitions limit parallelism: one consumer per partition in a group. Size partitions so peak throughput per partition stays comfortably below broker and consumer limits, and so the slowest consumer can keep up. Add headroom for growth, because increasing partitions later changes key-to-partition mapping and ordering for keyed topics.

**Storage tiers and lifecycle**

Hot data on fast storage, older data in cheaper tiers (infrequent access, archive), and deletion after the retention period. Estimate how much falls in each tier. Archive tiers have retrieval costs and minimum durations, which matter for backfills.

**Network costs**

Moving data between regions or out of a cloud costs money per GB, and between zones can cost too. A design that replicates 10 TB a day across regions or sends data to another cloud adds significant cost. Keep compute close to data.

**Cost structure of common services**

Storage per GB-month, compute per second or hour (clusters, warehouses, slots or credits), data scanned per TB (on-demand query engines), requests per million (object storage with many small files), streaming per shard or throughput unit, and data transfer. Knowing which dimension dominates for each service lets you optimize the right thing.

**Presenting estimates**

Write a small table on the board, use powers of ten, and say what would change the conclusion. "Even if events are twice as large, we stay under a terabyte a day, so the design holds." Precision is not the goal; the order of magnitude and the sensitivity are.

**Full estimate from business numbers**

```python
daily_users = 2_000_000
events_per_user = 40
event_bytes = 800
events_day = daily_users * events_per_user
peak_eps = events_day / 86_400 * 6
raw_gb_day = events_day * event_bytes / 1e9
stored_tb_3y = raw_gb_day / 8 * 365 * 3 / 1000
print(events_day, round(peak_eps), raw_gb_day, round(stored_tb_3y, 1))
```

**Output:** 80000000 5556 64.0 8.8. 80 million events a day, about 5,600 per second at peak, 64 GB raw per day, under 9 TB of compressed storage over three years.

**Sensitivity: which assumption matters**

```python
def scan_cost(tb_scanned_per_query, queries_per_day, usd_per_tb=6.0):
    return round(tb_scanned_per_query * queries_per_day * 30 * usd_per_tb)

base = scan_cost(0.5, 200)
partitioned = scan_cost(0.02, 200)
print(base, partitioned)
```

**Output:** 18000 720. Illustrative on-demand price: pruning partitions so each query scans 20 GB instead of 500 GB changes monthly cost by 25 times, far more than any storage decision.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Price estimates | AWS Pricing Calculator | Google Cloud Pricing Calculator |
| Cost tracking | Cost Explorer, CUR | Billing export to BigQuery |

## Examples

**Python: from events to storage**

```python
events_per_day = 500_000_000
event_kb = 1.0
avg_eps = events_per_day / 86_400
peak_eps = avg_eps * 5
raw_tb_day = events_per_day * event_kb / 1024**3
parquet_tb_year = raw_tb_day / 6 * 365
print(round(avg_eps), round(peak_eps), round(raw_tb_day, 2), round(parquet_tb_year, 1))
```

**Output:** 5787 28935 0.47 28.3. About 6,000 events per second on average, 29,000 at peak, half a terabyte raw per day, about 28 TB of Parquet per year.

**Python: Kafka partitions**

```python
import math

peak_mb_s = 28_935 * 1.0 / 1024
per_partition_mb_s = 5
consumer_rate_mb_s = 2
print(math.ceil(peak_mb_s / per_partition_mb_s), math.ceil(peak_mb_s / consumer_rate_mb_s))
```

**Output:** 6 15. Producers need 6 partitions, but slower consumers need 15: choose the larger, rounded up with headroom (for example 24).

**SQL: rough monthly cost**

```sql
CREATE TABLE costs AS SELECT * FROM (VALUES ('storage TB-month', 30, 20.0), ('query TB scanned', 200, 6.0), ('stream processing vCPU-hours', 2880, 0.06)) AS t(item, qty, unit_price_usd);
SELECT item, qty * unit_price_usd AS usd FROM costs ORDER BY usd DESC;
```

**Result:** query 1200, storage 600, streaming 172.8. Illustrative prices: scanning dominates, so partitioning and clustering matter most.

## Common Pitfalls

- Using averages and forgetting peaks
- Forgetting compression, replication and retention
- Precise numbers that hide wrong assumptions
- Ignoring the cost of scans and always-on compute

## Interview Questions

**1. How many events per second is 1 billion events a day?**

About 11,600 on average, and several times more at peak.

**2. How do you size Kafka partitions?**

Peak throughput divided by what one partition and one consumer can handle, take the larger, add headroom for growth.

**3. What usually dominates cost in analytics?**

Compute and data scanned, not storage.

## Interview Answers in Depth

**Estimate the storage for clickstream from 10 million daily users.**

**Strong answer:** Assume 50 events per user per day, so 500 million events, about 6,000 per second on average and maybe 30,000 at peak. At 1 KB each that is about 500 GB raw per day; Parquet with compression perhaps 60 to 100 GB per day, around 25 to 35 TB per year, plus raw JSON kept for 30 days. Then I check those assumptions with the interviewer.

**Follow-up: what dominates cost?** Probably queries scanning large ranges and streaming compute, so partition by date, cluster by common filters, and pre-aggregate popular metrics.

**Why use a peak factor?**

**Strong answer:** Systems must handle peaks, not averages; daily cycles and campaigns can produce several times the average load.

**Trap:** spending ten minutes on precise arithmetic instead of the design.

## Links

- Cloud Cost Basics and FinOps
- Kafka Architecture: Brokers, Topics, Partitions
