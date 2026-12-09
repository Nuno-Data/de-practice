# Podcasts and YouTube

## Overview

Podcasts and videos are good for **learning in gaps** (commuting, walking) and for hearing how experienced engineers explain trade-offs, which is exactly the skill interviews test. Use them for context and ideas; use books, documentation and practice for depth. Conference talks often explain the real design reasons behind a tool.

**Getting value from listening**

- Note one idea per episode and connect it to a page in this notebook
- Re-explain the idea in your own words the same day
- Watch conference talks about tools you use, especially "how it works inside" talks

## To Explore

**Podcasts**

| Podcast | Host | Focus |
|---|---|---|
| Data Engineering Podcast | Tobias Macey | Long interviews with tool creators and practitioners |
| The Joe Reis Show | Joe Reis | Data engineering practice, modeling and careers |
| Software Engineering Daily | Various hosts | Broad software and data infrastructure topics |

**YouTube channels**

| Channel | Content |
|---|---|
| Seattle Data Guy (Ben Rogojan) | Career advice, architecture explanations |
| Data with Zach (Zach Wilson) | Data engineering concepts, interviews and bootcamp material |
| CMU Database Group | University database lectures and talks from database builders |
| DataTalksClub | Zoomcamp lectures and talks |
| Databricks | Data + AI Summit talks |
| Confluent | Kafka Summit and Current conference talks, Kafka internals |
| dbt Labs | Coalesce conference talks |

**Conference talks worth searching for**

- Talks by the creators of Spark, Kafka, Flink, Iceberg and Delta on how they work inside
- "Lessons learned" migration talks from large companies
- Talks about data contracts, data quality and platform teams

## In Progress

| Episode or video | Source | Started | Idea to note |
|---|---|---|---|
| example: a talk on Iceberg internals | Conference recording | 2026-12-03 | Metadata files make snapshot isolation cheap |

**Python: time to catch up on a backlog**

```python
backlog_minutes = [52, 47, 61, 38, 75, 44]
commute_minutes_per_day, speed = 40, 1.25
days = sum(backlog_minutes) / speed / commute_minutes_per_day
print(sum(backlog_minutes), round(days, 1))
```

**Output:** 317 6.3. About five hours of episodes take six commuting days at 1.25 times speed.

## Completed

| Episode or video | Source | Key idea | Notebook page |
|---|---|---|---|
| example: an episode on data contracts | Data engineering podcast | Contracts are agreements enforced in CI | Source Systems and Data Contracts |

## Notes

- Speed up to 1.25 or 1.5 times for interviews; slow down for deep technical talks
- Conference talks are usually free on the organizers' YouTube channels some weeks after the event
- Listening is passive: always turn one idea into a note or a practice answer

## Links

- Blogs and Newsletters
- Source Systems and Data Contracts
