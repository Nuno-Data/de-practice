# Certifications

## Overview

Certifications help most when you **change cloud or move into data engineering**: they show structured knowledge and help with recruiter filters. They do not replace projects or experience. Choose one cloud certification that matches your target companies, and maybe one platform certification (Databricks, Snowflake, dbt, Kafka). Exam codes, prices and validity change: always check the official page before booking.

**How to prepare**

- Read the official exam guide and its domain weights
- Follow the vendor learning path and do the labs
- Take practice exams, then study every wrong answer
- Plan 4 to 8 weeks with about 8 to 10 hours a week for an associate exam

## To Explore

**Cloud data engineering certifications**

| Certification | Vendor | Notes |
|---|---|---|
| AWS Certified Data Engineer Associate (DEA-C01) | AWS | Glue, Redshift, Athena, EMR, Kinesis, Lake Formation; valid 3 years |
| Professional Data Engineer | Google Cloud | Design-heavy scenario questions: BigQuery, Dataflow, Pub/Sub, Dataproc, security |
| Fabric Data Engineer Associate (DP-700) | Microsoft | Microsoft Fabric: lakehouses, pipelines, Spark, real-time intelligence |
| Azure Databricks Data Engineer Associate (DP-750) | Microsoft | Azure Databricks, Unity Catalog, processing and deployment |

**Platform and tool certifications**

| Certification | Vendor | Notes |
|---|---|---|
| Data Engineer Associate and Data Engineer Professional | Databricks | Spark, Delta Lake, Lakeflow, Unity Catalog; Professional for experienced engineers |
| SnowPro Core and SnowPro Advanced: Data Engineer | Snowflake | Core was refreshed in 2026 with a new exam code; Advanced requires Core |
| dbt Analytics Engineering Certification | dbt Labs | Updated in 2026 for recent dbt Core versions; modeling, testing, Jinja, deployment |
| Confluent Certified Developer for Apache Kafka (CCDAK) | Confluent | Producers, consumers, Kafka Streams, schema registry; certificates expire, so renew |
| Terraform Associate (004) | HashiCorp | Terraform workflow, state, modules; 004 replaced 003 in January 2026 |

**Retired, do not book**

| Certification | Status |
|---|---|
| Azure Data Engineer Associate (DP-203) | Retired; replaced by DP-700 and DP-750 |

## In Progress

| Certification | Exam date | Practice score | Weakest domain |
|---|---|---|---|
| example: AWS Data Engineer Associate | 2027-02-15 | 68 percent | Security and governance |

**Python: split study hours by exam domain weights**

```python
weights = {"ingestion and transformation": 34, "data store management": 26, "operations and support": 22, "security and governance": 18}
hours = 60
plan = {d: round(hours * w / 100) for d, w in weights.items()}
print(plan, sum(plan.values()))
```

**Output:** {'ingestion and transformation': 20, 'data store management': 16, 'operations and support': 13, 'security and governance': 11} 60. Weights shaped like the DEA-C01 guide; check the current guide for the exact numbers.

## Completed

| Certification | Passed | Valid until | Badge link added to LinkedIn |
|---|---|---|---|
| example: dbt Analytics Engineering | 2026-10-30 | 2028-10-30 | yes |

## Notes

- One cloud certification is useful; three of them add little
- Associate-level exams test service knowledge; the Google Professional exam tests design judgment and is harder
- Practice exams from unofficial sites can be wrong: check doubtful answers in the official documentation
- Put certifications with their year on your CV and LinkedIn

## Links

- Monitoring, Security and Certification
- Monitoring, Security and Certification
- Courses
