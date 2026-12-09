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

## Deep Dive

**The first decision is not size**

It is kind: interactive or job, SQL or Spark, classic or serverless. All-purpose compute is for people. Job compute is for automation and cheaper. SQL warehouses are for BI. Choosing correctly saves more than any tuning.

**Sizing method**

Start with the data read by the largest stage. Aim for tasks of 100 to 200 MB, for example 400 GB of shuffle needs about 2,000 to 4,000 tasks. With 64 cores and 20 seconds per task, 3,000 tasks take about 16 minutes. If you need 8, double the cores. Then look at memory: spill means more memory per core or smaller partitions. Then run and correct. Interviewers want this reasoning and not a magic number.

**Few large or many small nodes**

Few large: less network shuffle, better for joins and memory-heavy work, bigger loss on failure. Many small: more disks and resilience, more shuffle traffic. For wide joins choose fewer and larger. For simple parsing many small are fine.

**Autoscaling, honestly**

Good for interactive and unpredictable work. For a job with a regular shape a fixed size can be faster, since adding nodes takes minutes and removing nodes loses cached and shuffle data. Streaming with classic autoscaling often does not shrink, and pipelines with enhanced autoscaling do better. Set sensible minimum and maximum.

**Spot machines**

Up to large discounts, and the cloud may take them away. Keep the driver on demand, executors on spot with fallback. Suits retryable batch. Not for a stream with a tight latency or a 10-hour stage near its end.

**Pools**

Keep idle machines ready, so start falls from several minutes to less than one. You pay the cloud for idle machines, not DBUs. With serverless available pools are less needed.

**Access modes**

Standard: many users share with isolation, governed by Unity Catalog, some low-level APIs are limited. Dedicated: one user or group, full features, including RDD and machine learning libraries. Choosing dedicated for everything gives 40 idle clusters. Choosing standard blindly breaks code using the Spark context.

**Policies**

Administrators limit machine types, maximum nodes, required tags, auto-termination. Without it one person starts 100 GPU nodes by mistake. Give policies by group: small for analysts, larger for engineers.

**Auto-termination**

60 minutes by default is not the best: at 7.5 per hour, 20 clusters idling one hour each day cost 150 per day. 15 to 30 minutes for interactive. Job compute ends at once.

**Runtime versions**

LTS for production. Each runtime has Spark, Delta, Python and library versions. Upgrade in development, compare results and time, then production, before the end of support.

**Diagnose before scaling**

Executors at 20 percent CPU: not more nodes, but skew, small number of partitions, driver work (collect, Python loop), or a slow source. One core busy and the rest idle is the classic sign of non-parallel code. Adding nodes doubles the cost and changes nothing.

**Estimate stage time**

```python
def stage_minutes(shuffle_gb, task_mb, cores, seconds_per_task):
    tasks = shuffle_gb * 1024 / task_mb
    return round(tasks), round(tasks / cores * seconds_per_task / 60, 1)

print(stage_minutes(400, 136, 64, 20), stage_minutes(400, 136, 128, 20))
```

**Output:** (3012, 15.7) (3012, 7.8)

**Scaling a job that is not parallel**

```python
def minutes(serial, parallel, nodes):
    return round(serial + parallel / nodes, 1)

for n in (2, 4, 8):
    t = minutes(20, 40, n)
    print(n, t, round(n * t / 60, 2))
```

**Output:** 2 40.0 1.33, then 4 30.0 2.0, then 8 25.0 3.33. Time falls little and node-hours rise, because 20 minutes are serial.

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

## Interview Answers in Depth

**How do you size a cluster?**

**Strong answer:** From data per stage, task size, cores and time goal, then memory from spill. I run with realistic data, look at CPU, spill, skew and shuffle in the Spark UI, and change one thing. For a regular job I fix size, for interactive use I autoscale.

**Trap:** choosing the largest because it feels safe.

**Job compute or all-purpose?**

**Strong answer:** Job compute for automation: isolated, versioned, cheaper, stops at the end. All-purpose for people. Sharing all-purpose between production jobs causes interference and higher price.

**A job became slow and the team added nodes without effect. Why?**

**Strong answer:** Serial work on the driver, skew, too few partitions, source limits, or waiting on locks. I check active tasks against cores and the longest task against the median.

**Follow-up: what if tasks are many and all slow?** Then spill, network, small files or an expensive UDF.

## Links

- Memory Management and Tuning
- Reducing Warehouse and Compute Costs
