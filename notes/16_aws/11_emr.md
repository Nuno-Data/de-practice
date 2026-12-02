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

## Links

- Architecture: Driver, Executors, Cluster Manager
- Managed Service for Apache Spark (formerly Dataproc)
