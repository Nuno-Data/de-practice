# Cheat Sheets

## Overview

Short reference tables for the facts that come up again and again in interviews and daily work. Each cheat sheet links back to the full page in this notebook. Review this page the evening before an interview.

## To Explore

**SQL: window functions and ranking**

| Need | Expression |
|---|---|
| Row number per group | ROW_NUMBER() OVER (PARTITION BY g ORDER BY x) |
| Ties share a rank, gaps after | RANK() |
| Ties share a rank, no gaps | DENSE_RANK() |
| Previous and next row | LAG(x) and LEAD(x) |
| Running total | SUM(x) OVER (ORDER BY d ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) |
| Seven-row moving average | AVG(x) OVER (ORDER BY d ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) |
| Filter on a window result | QUALIFY, or an outer query |

**SQL: rank functions on the same data**

```sql
SELECT v, ROW_NUMBER() OVER (ORDER BY v DESC, name) AS rn, RANK() OVER (ORDER BY v DESC) AS rk, DENSE_RANK() OVER (ORDER BY v DESC) AS drk FROM (VALUES ('a', 300), ('b', 300), ('c', 100)) t(name, v) ORDER BY rn;
```

**Result:** (300, 1, 1, 1), (300, 2, 1, 1), (100, 3, 3, 2)

**Spark settings and defaults**

| Setting | Default | Meaning |
|---|---|---|
| spark.sql.shuffle.partitions | 200 | Partitions after a shuffle |
| spark.sql.autoBroadcastJoinThreshold | 10 MB | Maximum size to broadcast automatically |
| spark.sql.adaptive.enabled | true (since 3.2) | Adaptive Query Execution |
| spark.sql.files.maxPartitionBytes | 128 MB | Maximum bytes per input partition |
| spark.executor.memoryOverhead | 10 percent, at least 384 MB | Off-heap memory per executor |

**Kafka essentials**

| Concept | Fact |
|---|---|
| Ordering | Only within a partition |
| Consumer group | Each partition is read by one consumer of the group |
| acks=all | Leader waits for all in-sync replicas |
| Idempotent producer | Prevents duplicates from producer retries |
| Retention | By time or size, independent of consumption |

**Python complexity**

| Operation | Average cost |
|---|---|
| list append, pop from the end | O(1) |
| list insert or pop at the front | O(n) |
| x in list | O(n) |
| x in set or dict key lookup | O(1) |
| sorted | O(n log n) |
| collections.deque appendleft | O(1) |

**Python: measure instead of guessing**

```python
import timeit

setup = "from collections import deque; l = list(range(20000)); d = deque(l)"
t_list = min(timeit.repeat("l.insert(0, 1); l.pop(0)", setup=setup, number=2000, repeat=3))
t_deque = min(timeit.repeat("d.appendleft(1); d.popleft()", setup=setup, number=2000, repeat=3))
print(t_list > 10 * t_deque)
```

**Output:** True. Inserting at the front of a list moves every element; a deque does it in constant time.

## In Progress

**Git and Linux commands used every day**

| Task | Command |
|---|---|
| See what changed | git status, git diff, git log --oneline --graph |
| Undo a commit that is pushed | git revert <commit> |
| Update a branch from main | git fetch then git rebase origin/main (or merge) |
| Find text in files | grep -rn "pattern" folder |
| Count lines per value in column 2 of a CSV | cut -d, -f2 file.csv, then sort, then uniq -c |
| Follow a log | tail -f app.log |
| Disk usage of folders | du -sh * |

**Shell: a classic text pipeline**

```bash
printf 'id,country\n1,PT\n2,DE\n3,PT\n4,FR\n5,PT\n' > users.csv
tail -n +2 users.csv | cut -d, -f2 | sort | uniq -c | sort -rn | head -2
```

**Output:** 3 PT, then 1 FR (counts are right-aligned by uniq). Skip the header, take column 2, count each value and show the top two.

## Completed

**Numbers to remember**

| Quantity | Value |
|---|---|
| Seconds in a day | 86,400 (about 100,000) |
| 1 million events a day | About 12 per second |
| 1 billion events a day | About 11,600 per second |
| Parquet versus raw JSON size | Often 3 to 10 times smaller |
| Target file size in a lake | 128 MB to 1 GB |
| Target Spark partition size | About 100 to 200 MB |

## Notes

- A cheat sheet is for review, not for learning: each row should remind you of something you already understand
- Add a row whenever you look something up twice
- Defaults change between versions: check the documentation for the version you use

## Links

- Window Functions
- Spark Tuning Checklist
- Text Processing: grep, sed, awk
