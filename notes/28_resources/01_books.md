# Books

## Overview

Books give the **deep mental models** that interviews test at senior levels: why systems are built the way they are, not only how to use a tool. Read a few core books well, take notes in your own words, and connect each chapter to a page in this notebook. Editions and publication years are given as known at the time of writing; check for newer editions before buying.

**How to read technical books for interviews**

- Read the core chapters first, skim the rest, come back when a topic comes up
- After each chapter write three sentences: the idea, an example from your work, an interview question it answers
- Explain one idea aloud each day; if you cannot explain it simply, reread it

## To Explore

**Core books (read these first)**

| Book | Authors | Why read it |
|---|---|---|
| Fundamentals of Data Engineering (2022) | Joe Reis, Matt Housley | The lifecycle view of the whole field: sources, ingestion, storage, transformation, serving, undercurrents |
| Designing Data-Intensive Applications | Martin Kleppmann (second edition with Chris Riccomini) | Replication, partitioning, transactions, consistency, batch and stream processing: the theory behind every system design answer |
| The Data Warehouse Toolkit, 3rd edition (2013) | Ralph Kimball, Margy Ross | Dimensional modeling: grain, facts, dimensions, SCD, many case studies |
| Streaming Systems (2018) | Tyler Akidau, Slava Chernyak, Reuven Lax | Event time, watermarks, windows, triggers and exactly-once, from the authors of the Dataflow model |

**Tool-focused books**

| Book | Authors | Topic |
|---|---|---|
| Spark: The Definitive Guide (2018) | Bill Chambers, Matei Zaharia | Spark APIs and internals |
| Learning Spark, 2nd edition (2020) | Jules Damji, Brooke Wenig, Tathagata Das, Denny Lee | Spark 3, Structured Streaming, Delta Lake |
| Kafka: The Definitive Guide, 2nd edition (2021) | Gwen Shapira, Todd Palino, Rajini Sivaram, Krit Petty | Kafka architecture and operations |
| Python for Data Analysis, 3rd edition (2022) | Wes McKinney | pandas and data manipulation |
| Delta Lake: The Definitive Guide (2024) | Denny Lee, Tristen Wentling, Scott Haines, Prashanth Babu | Delta tables, maintenance, streaming |
| Apache Iceberg: The Definitive Guide (2024) | Tomer Shiran, Jason Hughes, Alex Merced | Iceberg architecture and operations |
| Analytics Engineering with SQL and dbt (2023) | Rui Machado, Helder Russa | dbt and modeling in practice |

**Wider perspective**

| Book | Authors | Topic |
|---|---|---|
| Data Pipelines Pocket Reference (2021) | James Densmore | Short practical guide to pipeline patterns |
| Database Internals (2019) | Alex Petrov | Storage engines and distributed databases |
| SQL Performance Explained | Markus Winand | Indexes and query performance |
| Data Mesh (2022) | Zhamak Dehghani | Domain ownership and data as a product |
| Data Quality Fundamentals (2022) | Barr Moses, Lior Gavish, Molly Vorwerck | Data observability and reliability |
| Deciphering Data Architectures (2024) | James Serra | Warehouse, lake, lakehouse, fabric and mesh compared |

## In Progress

| Book | Started | Current chapter | Notes page |
|---|---|---|---|
| example: Fundamentals of Data Engineering | 2026-12-01 | 4 of 11 | Fundamentals pages in group 1 |

**Python: a reading plan that finishes on time**

```python
import math
from datetime import date, timedelta

pages_left, pages_per_day, rest_days_per_week = 420, 20, 1
reading_days = math.ceil(pages_left / pages_per_day)
calendar_days = reading_days + math.ceil(reading_days / (7 - rest_days_per_week)) * rest_days_per_week
print(reading_days, date(2026, 12, 5) + timedelta(days=calendar_days))
```

**Output:** 21 2026-12-30. Twenty pages a day with one rest day a week finishes a 420-page book in 25 days.

## Completed

| Book | Finished | Rating from 1 to 5 | Three key ideas |
|---|---|---|---|
| example: The Data Warehouse Toolkit | 2026-11-20 | 5 | Declare the grain; conformed dimensions; SCD type 2 |

## Notes

- Designing Data-Intensive Applications and Fundamentals of Data Engineering are the two books most often recommended for data engineering interviews
- Kimball's chapters 1 to 3 and the retail and inventory case studies cover most modeling interview questions
- Read Streaming Systems after the streaming pages in group 3; the first chapters are enough for interviews
- O'Reilly online learning and many public libraries give access to these books

## Links

- The Data Engineering Lifecycle
- Dimensional Modeling (Kimball)
- Courses
