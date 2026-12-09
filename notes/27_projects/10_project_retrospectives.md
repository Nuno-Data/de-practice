# Project Retrospectives

## Goal

A short retrospective after each project turns it into **interview stories and better next projects**. It records what you built, what went wrong, how you solved it, what the numbers were and what you would do differently. Interviewers ask exactly these questions: "what was the hardest part?", "what would you change?", "how did you test it?".

**When to write it**

- At the end of each project, and after each major milestone in a long project
- After an incident or a big bug, while the details are fresh

## Architecture

**Retrospective structure**

| Section | Questions to answer |
|---|---|
| Summary | What did I build, for whom, with which stack |
| Results | Volume, runtime, freshness, cost, test coverage |
| What went well | Decisions that worked and why |
| What went badly | Problems, bugs, wrong assumptions |
| Hardest problem | The problem, options considered, the solution, the evidence it worked |
| Lessons | What I now do differently |
| Next steps | Improvements if I had more time |
| Interview story | The STAR version in five sentences |

## Tech Stack

| Project | Main stack | Interview story to prepare |
|---|---|---|
| Project 1 API to warehouse | Python, Airflow, DuckDB or a warehouse | Handling rate limits and idempotent reruns |
| Project 2 dbt model | dbt, SQL | A grain or join bug caught by tests |
| Project 3 Spark lakehouse | PySpark, Delta or Iceberg | Deduplication and small files |
| Project 4 Kafka streaming | Kafka, stream processing | Late events and watermarks |
| Project 5 CDC | Debezium, MERGE | Deletes and ordering |
| Project 6 cloud platform | Terraform, CI, IAM | Least privilege and cost control |

## Steps

1. Collect the numbers: data volume, runtime, cost, tests.
1. Write what went well, what went badly and the hardest problem.
1. Turn the hardest problem into a STAR story with numbers.
1. Update the README with lessons and next steps.
1. Practice telling the story aloud in two minutes.

**Example retrospective (Project 1)**

- Summary: daily pipeline from a transit API to DuckDB with Airflow, 30 days backfilled
- Results: 1.2 million rows per day, 6 minutes per run, 9 tests, 0 duplicates after 3 reruns
- Went badly: the first version used now() for the run date, so the backfill loaded today 30 times
- Hardest problem: the API returned HTTP 429 during backfills; added back-off with Retry-After and limited concurrency to 2
- Lesson: use the logical date from the start and test reruns early

**Python: retro numbers into a STAR result sentence**

```python
before = {"runtime_min": 42, "duplicates": 1800, "failures_per_month": 6}
after = {"runtime_min": 6, "duplicates": 0, "failures_per_month": 1}
parts = [f"{k.replace('_', ' ')} {before[k]} to {after[k]}" for k in before]
print("Result: " + ", ".join(parts) + ".")
```

**Output:** Result: runtime min 42 to 6, duplicates 1800 to 0, failures per month 6 to 1. Numbers like these make the Result part of a STAR answer convincing.

## Challenges and Lessons

- Write the retrospective immediately; details fade within weeks
- Be honest about mistakes: they make the best interview stories
- Turn each lesson into a rule for the next project template
- Review old retrospectives before interviews

## Links

- Behavioral Questions and STAR Stories
- Interview Log and Lessons Learned
- Project Template
