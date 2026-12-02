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

## Links

- Reducing Warehouse and Compute Costs
- Workload Management and Concurrency
