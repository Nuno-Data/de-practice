# Compute: Clusters, Pools, Serverless

## Summary

Choose compute from **workload, language, access, startup, duration and cost**. Separate interactive development from production jobs.

## Key Concepts

| Option | Good for |
|---|---|
| Serverless | Managed supported workloads |
| Standard access mode | Shared governed work |
| Dedicated access mode | Assigned user or group |
| Job compute | One workflow run |
| Instance pool | Faster classic startup |
| SQL warehouse | SQL and BI |

- Standard mode was formerly called shared access mode
- Dedicated mode was formerly called single user access mode
- Serverless does not support instance pools, compute policies or Spark RDD APIs
- Free Edition offers serverless compute only

## AWS and GCP

| Compute choice | AWS | GCP |
|---|---|---|
| Databricks classic | Cloud instances in your account | Cloud instances in your account |
| Native serverless Spark | EMR Serverless, Glue | Managed Service for Apache Spark |

## Examples

**Python: choose a starting option**

```python
def choose(sql_only, needs_rdd, scheduled):
    if sql_only:
        return "SQL warehouse"
    if needs_rdd:
        return "classic compute"
    return "serverless job" if scheduled else "serverless notebook"

print(choose(True, False, False), choose(False, True, True), choose(False, False, True))
```

**Output:** SQL warehouse, classic compute, serverless job

**Python: estimate illustrative cost**

```python
workers, hours, instance_rate, platform_units, unit_rate = 4, 2, 0.5, 2, 0.3
cost = (workers + 1) * hours * instance_rate + (workers + 1) * hours * platform_units * unit_rate
print(round(cost, 2))
```

**Output:** 11.0 with invented rates, not a price quote

**Python: pool trade-off**

```python
runs, saved_minutes, idle_minutes = 10, 3, 60
print(runs * saved_minutes, idle_minutes)
```

**Output:** 30 startup minutes saved, compared with 60 idle minutes

## Common Pitfalls

- Leaving interactive compute running
- Using unsupported RDD code on serverless
- Giving every job its own oversized cluster

## Interview Questions

**1. Standard or dedicated access?**

Standard supports governed sharing. Dedicated is assigned to a user or group.

**2. Why use job compute?**

It isolates a scheduled workload and can end after the run.

**3. When is serverless unsuitable?**

When required APIs, networking or custom controls are unsupported.

## Links

- Memory Management and Tuning
- Reducing Warehouse and Compute Costs
