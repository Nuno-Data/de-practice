# Cloud Warehouses: Separating Storage and Compute

## Summary

Separated storage and compute let teams **scale, isolate and pay for them independently**. The exact degree of separation differs by platform.

## Key Concepts

| Benefit | Example |
|---|---|
| Independent scaling | More compute without copying data |
| Workload isolation | Separate ETL and BI compute |
| Elasticity | Resize or pause compute |
| Shared data | Several workloads use the same data |

- Data movement and cold caches still affect speed
- Cheap storage does not make poor queries cheap
- Pausing compute may not stop storage or service charges

## Deep Dive

**The old constraint**

In a shared-nothing cluster each node owned a part of the data on its disks. If you needed more CPU for month end, you bought nodes with disks, and moved data between them. If you needed more storage for history, you also bought CPU. Sizing meant the maximum of both, all year.

**What changes when they separate**

Data lives once in durable object storage. Compute machines are temporary, read what they need, and keep a local cache. Now you can start a second compute group for finance without copying data, double it for two hours, and stop it. Two teams cannot slow each other through CPU. This is a change of economics as much as of speed.

**The cost of separation**

Every read crosses a network. The remedy is layers of cache: memory, local SSD, and result cache. Stop the compute and the local cache is lost, so the first queries afterwards are slower. A very short suspend time saves idle cost and pays with cold reads. For a dashboard used every few minutes, keeping it running can be cheaper than restarting.

**How the three platforms differ**

Snowflake: virtual warehouses of sizes that you start and stop, billed per second with a 60-second minimum each time they resume. BigQuery: no machine to see, slots from a shared pool, paid by bytes scanned or by reserved capacity. Redshift: RA3 and newer provisioned clusters on managed storage, or serverless measured in RPUs, with data sharing to isolate workloads. All separate storage, but the unit you control and pay for is different.

**Per byte or per time**

Scan pricing rewards selecting few columns and good partitioning, and does not care how complex the query is, within limits. Time pricing rewards short runtime and high usage of the machine, and does not care how much is scanned. The same badly written query costs differently. SELECT * on a large table is expensive under scan pricing even with LIMIT 10, since LIMIT does not reduce the bytes billed on an unclustered table.

**Break-even calculation**

With an illustrative 6 per TiB and a capacity cost of 2,000 per month, the break-even is about 333 TiB per month. Below it, paying per scan is cheaper, and idle time is free. Above it, capacity is. Often a mixture wins: capacity for predictable transformations and on demand for rare exploration with a limit.

**Doubling a machine**

If a job scales perfectly, a machine twice as large takes half the time and costs the same. So bigger is free until scaling stops, and then it is waste. Try sizes: 16 minutes at 1 credit per hour, 8 at 2, 5 at 4, 4 at 8. Cost per run is 0.27, 0.27, 0.33, 0.53. Choose the last size where the cost stays nearly flat. Memory spill is a special reason to go up: a job that spills to remote storage can become more than twice as fast.

**What you still pay when paused**

Storage, history retained for recovery, materialized view maintenance, automatic clustering, streaming ingestion, network between regions, and metadata services. Pausing compute is not zero.

**Operational limits**

Network egress between clouds and regions is slow and charged. Keep compute near data. Concurrency still has a limit per compute group. Metadata operations such as listing thousands of tiny files are slow whichever size you buy.

**Isolation pattern**

Separate loading, transformation, BI and exploration. Give each a size, suspend time, maximum cost and owner tag. Four or five groups are enough. Forty groups mean forty cold caches and low usage.

**Break-even between two price models**

```python
price_per_tib, capacity = 6, 2000
choice = ["on demand" if t * price_per_tib < capacity else "capacity" for t in (100, 400)]
print(round(capacity / price_per_tib), choice)
```

**Output:** 333 ['on demand', 'capacity']

**Which size is worth it?**

```python
runs = {1: 16, 2: 8, 4: 5, 8: 4}
print({size: round(size * minutes / 60, 2) for size, minutes in runs.items()})
```

**Output:** {1: 0.27, 2: 0.27, 4: 0.33, 8: 0.53}

## AWS and GCP

| Platform | Storage | Compute |
|---|---|---|
| AWS Redshift managed storage | Managed storage backed by S3 | RA3, RG or serverless compute |
| GCP BigQuery | Managed BigQuery storage | On-demand or reserved capacity |
| Athena | S3 | Serverless queries |
| Snowflake | Managed cloud storage | Virtual warehouses |

## Examples

**Python: compare compute designs**

```python
hourly_rate = 4
always_on = 24 * 30 * hourly_rate
scheduled = 8 * 22 * hourly_rate
print(always_on, scheduled, round(1 - scheduled / always_on, 2))
```

**Output:** 2880 704 0.76 with an illustrative rate

**Python: isolate workloads**

```python
jobs = [("etl", 8), ("bi", 3), ("etl", 6), ("bi", 2)]
pools = {}
for workload, units in jobs:
    pools[workload] = pools.get(workload, 0) + units
print(pools)
```

**Output:** {'etl': 14, 'bi': 5}

**Python: estimate scan-based cost**

```python
tebibytes, price = 2.5, 6
print(tebibytes * price)
```

**Output:** 15.0 in the example currency. Check current regional prices.

**Snowflake: isolate compute**

```text
CREATE WAREHOUSE etl_wh WAREHOUSE_SIZE = 'SMALL' AUTO_SUSPEND = 60 AUTO_RESUME = TRUE;
CREATE WAREHOUSE bi_wh WAREHOUSE_SIZE = 'XSMALL' AUTO_SUSPEND = 60 AUTO_RESUME = TRUE;
```

## Common Pitfalls

- Leaving compute running
- Scaling before optimizing
- Treating every platform's pricing model as the same
- Ignoring network and cross-region charges

## Interview Questions

**1. Why separate storage and compute?**

To scale and isolate them independently.

**2. Does separation remove performance problems?**

No. Layout, pruning, caching and movement still matter.

**3. How do you isolate ETL from BI?**

Use separate compute or workload controls with suitable priorities.

## Interview Answers in Depth

**Why was separating storage and compute important?**

**Strong answer:** It lets several independent compute groups use one copy of the data, each sized and paid for separately. It removes contention between loading and BI and makes peaks affordable. The price is network reads, so caching, pruning and file layout remain essential.

**Follow-up: what remains coupled?** The catalog and transaction service, regional location, and the warm cache.

**How do you choose the size of a Snowflake warehouse?**

**Strong answer:** I run the real job at several sizes and compare time and credits. While doubling halves the time the cost is equal. I look at spilling, queueing and scanned partitions. Large for few heavy queries, more clusters for many small ones.

**Trap:** increasing size to solve queueing. Queueing is about concurrency.

**The bill doubled this month. Where do you look?**

**Strong answer:** Cost by workload, user and query fingerprint compared to last month. Then frequency, bytes or runtime, idle compute, retries, automatic services and storage history. I fix the top few, add budgets and limits, and confirm next week.

## Links

- Reducing Warehouse and Compute Costs
- Workload Management and Concurrency
