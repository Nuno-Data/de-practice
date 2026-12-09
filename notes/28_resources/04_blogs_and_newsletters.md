# Blogs and Newsletters

## Overview

Blogs and newsletters keep you current and give you **real architectures to talk about** in interviews ("Netflix handles this by..."). Company engineering blogs show how large teams solve problems at scale; newsletters summarize the week's news. Read a little every week instead of trying to follow everything, and save the best articles with a one-line summary.

**How to read for interviews**

- For each architecture article write: the problem, the solution, the trade-off, one number
- Prefer engineering blogs of companies you want to work for: interviewers like it when you know their stack
- Be careful with vendor blogs: useful, but they promote their own products

## To Explore

**Newsletters**

| Newsletter | Author or publisher | Focus |
|---|---|---|
| Data Engineering Weekly | Ananth Packkildurai | Weekly curated links on data engineering |
| Joe Reis on Substack | Joe Reis | Practice, modeling and the profession |
| Seattle Data Guy | Ben Rogojan | Career, consulting and real-world data engineering |
| Start Data Engineering | Joseph Machado | Practical tutorials and project-based learning |
| benn.substack | Benn Stancil | Opinions on the data and analytics industry |
| The Pragmatic Engineer | Gergely Orosz | Software engineering industry, broader than data |

**Company engineering blogs**

| Blog | Known for |
|---|---|
| Netflix TechBlog | Data platform, Iceberg (created at Netflix), experimentation |
| Uber Engineering | Large-scale real-time and batch platforms, Apache Hudi |
| Airbnb Engineering | Data quality, Minerva metrics platform, Airflow (created at Airbnb) |
| LinkedIn Engineering | Kafka (created at LinkedIn), streaming and data infrastructure |
| Spotify Engineering | Event delivery, data platform, Backstage |
| Databricks, Confluent, Snowflake and dbt blogs | Product deep dives and patterns, from the vendors themselves |

## In Progress

| Article | Source | Saved on | Why it matters |
|---|---|---|---|
| example: an article on a company's data lake migration | Company engineering blog | 2026-12-02 | Real numbers for a system design answer |

**Python: keep a reading queue manageable**

```python
queue = [("iceberg migration", 3, 15), ("kafka tiered storage", 2, 10), ("dbt mesh", 1, 20), ("data contracts", 3, 8), ("spark aqe internals", 2, 25)]
budget_minutes = 45
picked, used = [], 0
for title, priority, minutes in sorted(queue, key=lambda t: (-t[1], t[2])):
    if used + minutes <= budget_minutes:
        picked.append(title)
        used += minutes
print(picked, used)
```

**Output:** ['data contracts', 'iceberg migration', 'kafka tiered storage'] 33. Highest priority first, shortest first within a priority, inside a 45-minute weekly budget.

## Completed

| Article | Source | Key idea | Used in |
|---|---|---|---|
| example: an article on exactly-once processing | Streaming vendor blog | Idempotent sinks plus transactions | Pipeline and Streaming Questions |

## Notes

- Fifteen minutes three times a week is enough to stay current
- Save articles in one place (a read-later app or this page), not in many browser tabs
- Engineering blog posts make strong system design references: say what you learned and how you would adapt it

## Links

- Podcasts and YouTube
- Trade-offs and Decision Records
