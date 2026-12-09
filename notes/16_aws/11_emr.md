# EMR

## Summary

EMR runs Spark and other data frameworks on clusters, Kubernetes or serverless deployments. Choose from **customization, operations, startup and workload shape**.

## Key Concepts

| Deployment | Strong fit |
|---|---|
| EMR on EC2 | Custom clusters |
| EMR on EKS | Spark on Kubernetes |
| EMR Serverless | Managed supported jobs |
| Instance fleet | Flexible EC2 capacity |
| Managed scaling | Change eligible cluster size |

- Keep durable data outside cluster disks
- Use interruption-tolerant work for Spot capacity

## Deep Dive

**Three deployments, one engine**

EC2: full control, fleets, all frameworks, cheapest at large constant scale if you operate well. EKS: Spark on an existing Kubernetes platform. Serverless: submit and forget, with pre-initialized capacity optional. The default for a new team without special needs is Serverless or Glue. Then justify EC2.

**Node roles**

Primary coordinates. Core nodes run tasks and HDFS. Task nodes only run tasks. Spot only on task nodes, since losing core nodes may lose HDFS blocks. On demand for primary and a minimum of core. If data and shuffle recovery are planned, more can be Spot. Interviewers check exactly that.

**Transient clusters**

One per job or day: start, steps, terminate. Data on S3, metadata in Glue catalog, logs on S3. Long-running clusters accumulate drift, old versions and idle time. Auto-termination on idle.

**Instance fleets**

Several instance types and zones with allocation by price-capacity. Asking for only one type in one zone gives interruptions and failed starts. Graviton instances often give better price for performance. Memory-optimized for joins, compute-optimized for parsing, storage with NVMe for shuffle.

**Sizing executors**

Leave one core and some memory per node to the system, about 5 cores per executor, memory overhead 10 percent or more. For 16 cores and 128 GB: 3 executors of 5 cores, about 37 GB heap plus overhead each. EMR defaults and dynamic allocation do it reasonably, know the reasoning. Example calculates.

**EMRFS and committers**

Use s3:// (EMRFS) with the S3-optimized committer for Parquet. Table formats avoid the problem. Never trust rename.

**EMR runtime**

An optimized Spark with compatible API, claimed faster than open source. Measure with yours. Version pin: emr-7.x includes a specific Spark version. Upgrade in test with result comparison.

**Managed scaling**

By YARN metrics, with minimum and maximum, and core against task limits. Shuffle awareness avoids removing nodes with needed data. For steady batch a fixed size can be quicker.

**Serverless details**

Application with maximum capacity (limit the bill), worker sizes, pre-initialized workers for start in seconds, per-job roles, custom images. Shuffle-optimized disks for heavy shuffle.

**Security**

Runtime roles per step, Lake Formation integration, encryption at rest and in transit, private subnets, no open 8088 to the internet (such clusters are found and misused for mining within hours). Kerberos if required.

**Cost**

EMR fee plus EC2 plus EBS plus S3 plus NAT. Compare per job: runtime x nodes x (fee + price). Spot savings minus repeated work.

**Executor layout**

```python
def layout(cores, mem_gb, per_exec=5, overhead=0.10):
    execs = (cores - 1) // per_exec
    total = (mem_gb - 8) / execs
    return execs, round(total / (1 + overhead), 1), round(total - total / (1 + overhead), 1)

print(layout(16, 128))
```

**Output:** (3, 36.4, 3.6). Executors per node, heap GB and overhead GB, leaving 8 GB and one core to the system.

**Is Spot cheaper after interruptions?**

```python
def cost(price, hours, redo_share):
    return round(price * hours * (1 + redo_share), 2)

print(cost(1.00, 10, 0), cost(0.35, 10, 0.25), cost(0.35, 10, 2.0))
```

**Output:** 10.0 4.38 10.5. Spot stays cheap until repeated work becomes very large.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Cluster Spark | EMR | Managed Service for Apache Spark clusters |
| Serverless Spark | EMR Serverless, Glue | Managed Service for Apache Spark serverless |
| Kubernetes | EMR on EKS | Spark on GKE |

## Examples

**Python: choose a deployment**

```python
def choose(custom, kubernetes):
    return "EMR on EKS" if kubernetes else "EMR on EC2" if custom else "compare EMR Serverless and Glue"

print(choose(False, True), "|", choose(False, False))
```

**Output:** EMR on EKS | compare EMR Serverless and Glue

**Python: estimate task waves**

```python
import math

tasks, cores, seconds = 600, 100, 30
print(math.ceil(tasks / cores) * seconds)
```

**Output:** 180 seconds before overhead and skew

**Python: compare Spot retry cost (illustrative)**

```python
on_demand, spot, repeated_fraction = 100, 35, 0.25
print(on_demand, spot * (1 + repeated_fraction))
```

**Output:** 100 43.75 with invented values

**Submit a serverless Spark job**

```text
aws emr-serverless start-job-run --application-id APP_ID --execution-role-arn ROLE_ARN --job-driver file://job-driver.json
```

## Common Pitfalls

- Keeping a cluster alive without work
- Using Spot for an intolerant driver without planning
- Storing only copies on HDFS

## Interview Questions

**1. EMR or Glue?**

EMR offers broad deployment and framework control. Glue provides managed data integration features.

**2. Why use S3?**

Data can outlive compute.

**3. How do you use Spot safely?**

Use checkpoints, retries, diversification and suitable on-demand capacity.

## Interview Answers in Depth

**Glue, EMR Serverless or EMR on EC2?**

**Strong answer:** Glue for ETL with little operation and catalog integration. EMR Serverless for Spark with more control of versions and size. EC2 for large constant loads, special frameworks, fine cost control. I test a real job for cost and time.

**Trap:** "EMR is for big data, Glue for small".

**How do you use Spot safely?**

**Strong answer:** Task nodes, several types and zones, retryable stages, checkpoint between stages, on-demand primary and core, external or preserved shuffle where possible, deadline with fallback to on demand.

**Follow-up: the job misses its deadline?** Mixed capacity with an on-demand base and switch of retries.

**A Spark job fails after upgrading EMR. What do you do?**

**Strong answer:** Compare Spark versions and changed defaults (ANSI mode, date parsing, AQE), dependencies, plan and results. Pin the old version, reproduce small, fix and add a regression comparison.

## Links

- Architecture: Driver, Executors, Cluster Manager
- Managed Service for Apache Spark (formerly Dataproc)
