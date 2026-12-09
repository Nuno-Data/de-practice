# Official Documentation

## Overview

Official documentation is the **source of truth** for exact behaviour, defaults and limits, and it is updated with every release, unlike books and blog posts. Learn to navigate the docs of your main tools quickly: concepts pages for understanding, reference pages for exact syntax, and release notes for changes. In interviews it is fine to say "I would check the documentation for the exact limit", as long as you know the concept.

**How to read documentation well**

- Start with the concepts or architecture section, not the API reference
- Check the version selector: answers differ between versions
- Read the release notes of tools you use every quarter
- Note defaults that matter (for example spark.sql.shuffle.partitions = 200) in this notebook

## To Explore

**Processing and storage engines**

| Tool | Where to find the docs | Read first |
|---|---|---|
| Apache Spark | spark.apache.org/docs | SQL performance tuning, Structured Streaming guide, configuration |
| Apache Kafka | kafka.apache.org/documentation | Design section: log, replication, delivery semantics |
| Apache Flink | nightlies.apache.org/flink | Concepts: stateful stream processing, time, checkpoints |
| Apache Iceberg | iceberg.apache.org/docs | Table spec, partitioning, maintenance |
| Delta Lake | docs.delta.io | Transaction log, MERGE, optimizations |
| DuckDB | duckdb.org/docs | SQL dialect, Parquet and file functions |
| PostgreSQL | postgresql.org/docs | Indexes, EXPLAIN, MVCC, logical replication |

**Tools and platforms**

| Tool | Where to find the docs | Read first |
|---|---|---|
| dbt | docs.getdbt.com | Best practice guides, incremental models, tests |
| Apache Airflow | airflow.apache.org/docs | Core concepts, best practices, scheduling |
| Terraform | developer.hashicorp.com/terraform | Language, state, modules |
| Docker and Kubernetes | docs.docker.com and kubernetes.io/docs | Concepts sections |
| Python | docs.python.org | Library reference for itertools, collections, concurrent.futures |

**Cloud providers**

| Cloud | Where to find the docs | Read first |
|---|---|---|
| AWS | docs.aws.amazon.com | Analytics services, Well-Architected data analytics lens |
| Google Cloud | cloud.google.com/docs | BigQuery best practices, Dataflow concepts |
| Microsoft Azure | learn.microsoft.com | Fabric and Azure Databricks data engineering |

## In Progress

| Documentation section | Tool and version | Why | Notes page |
|---|---|---|---|
| example: Structured Streaming programming guide | Spark 4 | Watermarks and output modes | Structured Streaming |

**Python: the standard library documents itself**

```python
import itertools, inspect

doc = inspect.getdoc(itertools.groupby)
print(doc.splitlines()[0])
print([(k, len(list(g))) for k, g in itertools.groupby("aaabccdd")])
```

**Output:** make an iterator that returns consecutive keys and groups from the iterable. Then [('a', 3), ('b', 1), ('c', 2), ('d', 2)]. help() and inspect.getdoc show the official docstring offline; note that groupby only groups consecutive equal keys, so sort first.

## Completed

| Documentation section | Tool | Key facts noted |
|---|---|---|
| example: Kafka design section | Apache Kafka | Ordering per partition, acks, ISR, idempotent producer |

## Notes

- Documentation answers "what exactly" questions; books answer "why" questions
- Bookmark the version of the docs that matches what you run
- Release notes reveal deprecated features before they break your pipelines
- Vendor limits and prices change: always check the current docs, not old blog posts

## Links

- Cheat Sheets
- Structured Streaming
