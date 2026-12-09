# Monitoring, Security and Certification

## Summary

Operate AWS data systems with **metrics, logs, audit, recovery and cost controls**. Use certification to organize knowledge and projects to prove it.

## Key Concepts

| Need | AWS service |
|---|---|
| Metrics, logs and alarms | CloudWatch |
| API audit | CloudTrail |
| Configuration history | AWS Config |
| Secrets | Secrets Manager |
| Keys | KMS |
| Sensitive S3 data | Macie |
| Threat findings | GuardDuty |

**Data Engineer Associate exam guide checked**

| Domain | Weight |
|---|---|
| Data ingestion and transformation | 34% |
| Data store management | 26% |
| Data operations and support | 22% |
| Data security and governance | 18% |

- The checked passing score was 720 on a scale from 100 to 1,000
- Confirm the current guide before registering

## Deep Dive

**Three layers of monitoring**

Data: freshness, volume, quality. Pipeline: duration, errors, lag, retries. Infrastructure: CPU, memory, throttles. Alert on the first, diagnose by the second and third. An EMR cluster with perfect CPU may write empty tables.

**CloudWatch in practice**

Metrics (custom by embedded metric format in logs), logs with retention, alarms with M of N datapoints, composite alarms to reduce noise, anomaly detection, Logs Insights queries. "Missing data" treatment is decisive: a job that does not run sends no metric, and an alarm with missing data as "not breaching" stays green. Treat missing as breaching for heartbeats. This trap is worth a story.

**Costs of monitoring**

Logs ingestion is often bigger than compute for chatty jobs. Set retention (default never expires), log levels, sampling. High-cardinality custom metrics (per file name) can be thousands of metrics.

**CloudTrail**

Management events per default (90 days of history), organization trail to a locked bucket in the log account. Data events (S3 objects, Lambda) optional and paid. Without data events nobody can say who read the file. Decide before the incident.

**Detective and preventive**

Preventive: SCP, IAM, Block Public Access, KMS. Detective: GuardDuty, Security Hub, Config, Macie, Access Analyzer. Responsive: EventBridge rule to a Lambda or a ticket. Map each risk to one of each kind. A structured answer to "how do you secure a data platform?".

**KMS**

Envelope encryption: data key encrypts data, KMS key encrypts the data key. So KMS is not called for each byte. Key policy is the root of access. Deletion has a waiting period of 7 to 30 days, after that data is unreadable forever: alarm on ScheduleKeyDeletion. Rotation keeps old material to decrypt old data.

**Secrets**

Secrets Manager with rotation, Parameter Store for configuration. IAM authentication to RDS and Redshift avoids passwords. Never in environment variables visible to everybody with console access.

**Recovery**

RPO: how much data may be lost. RTO: how long until service. Four patterns: backup and restore (hours), pilot light (tens of minutes), warm standby (minutes), active-active (near zero) with rising cost. AWS Backup with vault lock in another account. A restore test each quarter with time recorded. Untested backup is hope.

**Incident with data**

Stop the pipeline, preserve evidence, determine time range and consumers, restore last good, backfill, communicate, prevent. Write a timeline.

**The exam**

Data Engineer Associate asks for the best service under constraints. Read for: least operational effort, cost, latency, existing technology. Typical pairs: Kinesis against MSK, Glue against EMR, Athena against Redshift, Firehose against Lambda, Lake Formation against IAM, DMS against zero-ETL. Know why the wrong answers are wrong. Weights and names change, so use the current guide.

**From certificate to job**

Describe one built project with architecture, numbers, failure, cost and what you would change. It carries more than a badge.

**Missing data must alarm**

```python
def alarm(values, limit, missing):
    return any(v > limit if v is not None else missing == "breaching" for v in values)

ages = [10, 12, None, None]
print(alarm(ages, 60, "notBreaching"), alarm(ages, 60, "breaching"))
```

**Output:** False True. The job stopped sending its age metric, and only the second setting notices.

**Cheapest pattern that meets the goal**

```python
patterns = [("backup and restore", 480, 1), ("pilot light", 60, 3), ("warm standby", 10, 6), ("active-active", 1, 12)]

def choose(rto_minutes):
    return min((p for p in patterns if p[1] <= rto_minutes), key=lambda p: p[2])[0]

print(choose(600), choose(30), choose(5), sep=" | ")
```

**Output:** backup and restore | warm standby | active-active. Recovery minutes and relative cost are illustrative.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Monitoring | CloudWatch | Cloud Monitoring |
| Audit | CloudTrail | Cloud Audit Logs |
| Certification | Data Engineer Associate | Professional Data Engineer |

## Examples

**Python: study plan from the checked weights**

```python
weights = {"ingest": 34, "store": 26, "operate": 22, "secure": 18}
print({name: round(50 * weight / 100, 1) for name, weight in weights.items()})
```

**Output:** 17.0, 13.0, 11.0 and 9.0 hours in a 50-hour plan

**SQL: find actionable pipeline failures**

```sql
CREATE TABLE runs AS SELECT * FROM (VALUES ('orders', true, 20, 30), ('customers', true, 90, 60), ('sales', false, 10, 30)) AS t(name, correct, delay, limit_minutes);
SELECT name FROM runs WHERE NOT correct OR delay > limit_minutes ORDER BY name;
```

**Result:** customers and sales

**Python: alarm after repeated breaches**

```python
values, limit = [1, 8, 9, 2], 5
print(any(all(value > limit for value in values[i:i + 2]) for i in range(len(values) - 1)))
```

**Output:** True

**Python: remove sensitive log values**

```python
event = {"run_id": "r1", "token": "secret-value", "rows": 20}
print({key: "REDACTED" if key == "token" else value for key, value in event.items()})
```

**Output:** the token is REDACTED, while other values remain.

## Common Pitfalls

- Alerting on every retry
- Sending secrets to logs
- Studying an old exam guide
- Having no tested restore

## Interview Questions

**1. CloudWatch or CloudTrail?**

CloudWatch covers operational telemetry. CloudTrail records supported API activity.

**2. What should pipeline alerts cover?**

User-impacting correctness, freshness, failure, delay and cost.

**3. How do you prove AWS skill?**

Build, secure, test, operate and explain small complete projects.

## Interview Answers in Depth

**How do you monitor data pipelines on AWS?**

**Strong answer:** Data SLOs with custom metrics, alarms that treat missing data as failure, structured logs with run ID, failure events through EventBridge, dashboards for lag and cost, runbooks and owners. A synthetic record tests the path.

**Trap:** only alarms on job failure.

**What is envelope encryption?**

**Strong answer:** A data key encrypts the object, and a KMS key encrypts the data key, stored beside it. To read, the service asks KMS to decrypt the data key if policy allows. It is fast, auditable and revocable.

**Follow-up: what if the KMS key is deleted?** After the waiting period the data is permanently unreadable, so I alarm on scheduling and limit who can do it.

**How do you prepare for the loss of a region?**

**Strong answer:** Define RPO and RTO by product, replicate data and keys, infrastructure as code, choose the cheapest pattern that meets them, practise failover and return, and include upstream sources.

## Links

- Monitoring, Alerting and SLAs
- Certifications
