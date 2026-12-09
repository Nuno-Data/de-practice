# AWS Overview: Accounts, Regions, Billing

## Summary

AWS separates work with **accounts, organizations, Regions and Availability Zones**. Plan ownership, access, location and cost before creating data services.

## Key Concepts

| Item | Purpose |
|---|---|
| Account | Security, resource and billing boundary |
| Organization | Groups and governs accounts |
| Region | Geographic location |
| Availability Zone | Isolated location within a Region |
| Tag | Attributes resources and cost |
| Service control policy | Limits available account permissions |

- Separate production from experiments
- Budgets provide alerts and can support actions, but are not an instant universal spending cap

## Deep Dive

**The account is the strongest wall**

Two IAM roles in one account are separated by policies, and one mistake opens both. Two accounts are separated by default: nothing crosses unless both sides allow it. Quotas, costs and damage are also per account. So the first architecture answer is a multi-account design: management (billing and organization only), security and log archive, network, shared services such as CI, and for each domain a development and a production account. Workloads never run in the management account.

**Organization and guardrails**

Organizational units group accounts. A service control policy sets the maximum that any identity in the account may do, also its administrators. It grants nothing. Typical rules: only two regions, no disabling of CloudTrail, no public S3, no root use. Say "SCP limits, IAM grants" and you are right.

**Region and Availability Zone**

A region has several zones, each with separate power and network, a few milliseconds or less between them. Multi-AZ protects from the loss of a zone. Traffic between zones is charged in both directions. A Kafka cluster with replication 3 in three zones pays it all day. A Spark cluster can sit in one zone, because it can be restarted elsewhere. Choose per workload: stateful service in several zones, disposable compute in one.

**Where data engineers lose money**

NAT Gateway: charged per GB processed. 10 TB a day from private subnets to S3 through NAT costs around 450 per day at an illustrative 0.045 per GB. The same traffic through an S3 gateway endpoint is free of that charge. This one example, with the number, is known by every experienced AWS engineer. Others: forgotten EBS volumes and snapshots, old S3 versions, CloudWatch logs without retention, cross-AZ traffic, idle Redshift and EMR.

**Billing analysis**

Cost and Usage Report (Data Exports) to S3, queried by Athena. Activate cost allocation tags, because tags do not appear for the past. Cost Explorer shows trends, Cost Anomaly Detection warns, Budgets alert and may act. Commitments: Savings Plans for compute, reservations for Redshift and RDS. Commit only to the stable base.

**Identity for people**

IAM Identity Center with the company directory, permission sets per account, temporary credentials, multifactor. No IAM users with access keys on laptops. Root user locked away with hardware multifactor.

**Infrastructure as code**

Terraform, CDK or CloudFormation. State protected. Change through pull request and a deployment role. Drift detection. A pipeline that was clicked together cannot be rebuilt in another region.

**Shared responsibility**

AWS secures the cloud, you secure what is in it. For managed services you still own data, access, encryption choice, network exposure and backups. In Lambda you own code and permissions. People who say "RDS is managed so backups are solved" have not tested a restore.

**Well-Architected**

Operational excellence, security, reliability, performance, cost, sustainability. Use these as checklist for a design answer: two sentences each. It structures a system design interview in five minutes.

**NAT or gateway endpoint**

```python
tb_day, nat_per_gb = 10, 0.045
daily = tb_day * 1000 * nat_per_gb
print(round(daily), round(daily * 30), 0)
```

**Output:** 450 13500 0. Illustrative processing cost per day and month through NAT, and through an S3 gateway endpoint.

**A service control policy limits and never grants**

```python
def allowed(action, scp, iam):
    return action in scp and action in iam

scp = {"s3:GetObject", "s3:PutObject"}
print(allowed("s3:GetObject", scp, {"s3:GetObject"}), allowed("ec2:RunInstances", scp, {"ec2:RunInstances"}), allowed("s3:PutObject", scp, set()))
```

**Output:** True False False

## AWS and GCP

| Concept | AWS | GCP |
|---|---|---|
| Main boundary | Account | Project |
| Grouping | Organizations and OUs | Organization and folders |
| Cost labels | Tags | Labels |

## Examples

**Python: validate tags**

```python
required = {"environment", "owner", "cost_center"}
tags = {"environment": "dev", "owner": "data"}
print(sorted(required - tags.keys()))
```

**Output:** ['cost_center']

**SQL: attribute invented cost**

```sql
CREATE TABLE costs AS SELECT * FROM (VALUES ('sales', 'Redshift', 40), ('sales', 'S3', 5), (NULL, 'Glue', 10)) AS t(team, service, cost);
SELECT COALESCE(team, 'untagged') AS team, SUM(cost) AS cost FROM costs GROUP BY 1 ORDER BY 1;
```

**Result:** sales 45, untagged 10

**Python: check Region alignment**

```python
regions = {"bucket": "eu-west-1", "job": "eu-west-1", "warehouse": "us-east-1"}
print([name for name, region in regions.items() if region != regions["bucket"]])
```

**Output:** ['warehouse']

**AWS CLI: confirm identity and Region**

```text
aws sts get-caller-identity
aws configure get region
```

## Common Pitfalls

- Using the root user for daily work
- Mixing production and experiments
- Ignoring data transfer between Regions and zones

## Interview Questions

**1. Account or Region?**

An account is an administrative boundary. A Region is a geographic location.

**2. Why use several accounts?**

To isolate environments, teams, permissions and cost.

**3. How do you attribute cost?**

Use accounts, tags, billing data and owners.

## Interview Answers in Depth

**Why use several AWS accounts?**

**Strong answer:** Isolation of damage, permissions, quotas and cost. Production is separate from development, logs and security from both, and guardrails apply by organizational unit. Access between accounts uses roles.

**Follow-up: what is the cost?** More network and identity design, so I automate account creation.

**The AWS bill rose 40 percent. How do you investigate?**

**Strong answer:** Cost Explorer by service, account, usage type and tag, compared by day. Then the usage type: NAT bytes, cross-AZ, requests, storage versions, compute hours. I link it to deployments, fix the cause, and add an anomaly alert.

**Trap:** only looking at EC2.

**Multi-AZ or multi-region?**

**Strong answer:** Multi-AZ for usual availability. Multi-region for regional disaster, latency or law, after defining data loss and recovery time, as it doubles complexity. I test failover.

## Links

- Cloud Cost Basics and FinOps
- GCP Overview: Projects, Regions, Billing
