# Cloud Questions

## Overview

Cloud questions check whether you can **choose and combine managed services** for a data platform and explain **security, cost and reliability** on them. Interviewers rarely want exact limits; they want to hear that you know the main service per job on at least one cloud, the equivalents on others, and the trade-offs: serverless versus clusters, managed versus self-hosted, and how IAM, networking and cost work.

| Job | AWS | GCP | Azure |
|---|---|---|---|
| Object storage | S3 | Cloud Storage | ADLS Gen2 and Blob Storage |
| Warehouse | Redshift | BigQuery | Synapse dedicated pools, Fabric Warehouse |
| Spark | EMR, Glue | Managed Spark (formerly Dataproc), Serverless for Apache Spark | Databricks, Fabric Spark, Synapse Spark |
| Streaming ingestion | Kinesis Data Streams, MSK | Pub/Sub, Managed Kafka | Event Hubs |
| Stream processing | Managed Service for Apache Flink | Dataflow | Stream Analytics, Databricks |
| Orchestration | MWAA, Step Functions | Managed Airflow (Composer), Workflows | Data Factory, Fabric pipelines |
| Catalog and governance | Glue Data Catalog, Lake Formation | Dataplex, BigLake | Unity Catalog on Databricks, Purview |
| Secrets | Secrets Manager | Secret Manager | Key Vault |
| Monitoring | CloudWatch | Cloud Monitoring and Logging | Azure Monitor |

**Themes that come up in every cloud interview**

- IAM: roles for services, least privilege, no long-lived keys
- Networking: private endpoints, VPCs, egress costs
- Encryption at rest and in transit, customer-managed keys
- Cost: pay-per-query versus provisioned, auto-suspend, spot, lifecycle
- Infrastructure as code (Terraform) and separate environments

## Questions

1. Design a simple batch platform on AWS or GCP and name each service.
1. Serverless or a cluster: how do you choose?
1. How do you give a pipeline access to a bucket securely?
1. How does BigQuery pricing work, and how do you control it?
1. What is the difference between S3 storage classes, and when do you use lifecycle rules?
1. How would you move a pipeline from AWS to GCP?
1. How do you handle secrets in cloud pipelines?
1. How do you make a data platform reliable across zones or regions?

## Answers

**1. A simple batch platform.**

**Strong answer:** On AWS: sources land in S3 (raw zone) through DMS for databases and Lambda or AppFlow for APIs; Glue or EMR Serverless jobs clean data into Parquet or Iceberg tables in a curated zone, registered in the Glue Data Catalog; Redshift or Athena serve analytics; MWAA orchestrates; CloudWatch alerts; Lake Formation and IAM control access. On GCP the same flow is Cloud Storage, Datastream, Dataflow or Serverless for Apache Spark, BigQuery, Managed Airflow and Cloud Monitoring.

**Follow-up: why not only BigQuery?** You could: load raw data into BigQuery and transform with SQL and dbt. That is often the simplest design for SQL-heavy teams.

**2. Serverless or cluster?**

**Strong answer:** Serverless for spiky or small workloads and small teams: no idle cost, no cluster management, but less control and sometimes a higher unit price. Clusters for steady heavy workloads, special libraries or fine tuning. Look at utilization: a cluster busy 20 hours a day is usually cheaper than serverless.

**Python: break-even between serverless and a cluster**

```python
cluster_per_hour = 12.0
serverless_per_busy_hour = 20.0
for busy_hours in (4, 14, 20):
    print(busy_hours, round(24 * cluster_per_hour), round(busy_hours * serverless_per_busy_hour))
```

**Output:** 4 288 80 / 14 288 280 / 20 288 400. With these illustrative prices, serverless is cheaper until about 14 busy hours a day.

**3. Secure bucket access.**

**Strong answer:** The job runs with a role (an IAM role on AWS, a service account on GCP, a managed identity on Azure) that has only the permissions it needs on that bucket or prefix. There are no access keys in code. Encryption is on, public access is blocked, the bucket policy denies non-TLS access, and access is logged.

**Policy shape (AWS, least privilege on one prefix)**

```python
import json

policy = {"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject"], "Resource": "arn:aws:s3:::example-lake/raw/orders/*"}, {"Effect": "Allow", "Action": "s3:ListBucket", "Resource": "arn:aws:s3:::example-lake", "Condition": {"StringLike": {"s3:prefix": ["raw/orders/*"]}}}]}
actions = sorted(a for s in policy["Statement"] for a in ([s["Action"]] if isinstance(s["Action"], str) else s["Action"]))
print(actions, "*" in json.dumps(policy["Statement"][0]["Action"]))
```

**Output:** ['s3:GetObject', 's3:ListBucket', 's3:PutObject'] False. Three specific actions on one prefix and no wildcard actions. Checked as JSON only, not applied to an AWS account.

**4. BigQuery pricing.**

**Strong answer:** On-demand charges per byte scanned; capacity pricing (editions) charges for slots, with reservations and autoscaling. Storage is billed separately, with lower prices for long-term storage. Control cost with partitioning and clustering, avoiding SELECT *, maximum bytes billed per query, quotas, and dry runs to see bytes before running.

**5. Storage classes and lifecycle.**

**Strong answer:** Standard for hot data; infrequent-access classes for data read rarely, with retrieval fees; archive classes for compliance copies, with retrieval delays and minimum storage durations. Lifecycle rules move objects between classes by age and delete expired data. Intelligent-Tiering or Autoclass can do it automatically.

**6. Moving between clouds.**

**Strong answer:** Map services one by one, keep open formats (Parquet, Iceberg) and portable tools (Spark, dbt, Airflow, Terraform), move data with transfer services, run both in parallel and reconcile outputs before switching. Watch egress cost and IAM differences.

**7. Secrets.**

**Strong answer:** Store them in the secret manager, give the job's identity permission to read only its secrets, never put them in code, images or logs, rotate them, and prefer identity federation over static credentials.

**8. Reliability across zones and regions.**

**Strong answer:** Managed services are usually multi-zone already. For regional failure: replicate storage to another region, keep infrastructure as code so the stack can be recreated, back up metadata and catalogs, and define RPO and RTO with the business, because multi-region doubles some costs.

## Mistakes to Avoid

- Listing services without explaining why each one
- Access keys in code or environment files
- Ignoring egress and idle cluster costs
- Claiming exact limits or prices you are not sure about
- Knowing only one cloud's names: learn the equivalents

## Practice Log

| Date | Question | Cloud | Gap | Next step |
|---|---|---|---|---|
| example | Design batch platform | GCP | Forgot catalog and IAM | Redo with security layer |

## Links

- AWS Overview: Accounts, Regions, Billing
- BigQuery Fundamentals
- Cloud Cost Basics and FinOps
