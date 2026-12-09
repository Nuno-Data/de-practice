# Spark Questions

## Overview

Spark questions test whether you understand **how distributed processing works**, not whether you remember API names. Expect questions on the **architecture** (driver, executors, tasks), **lazy evaluation**, **shuffles and partitions**, **joins and skew**, **memory and out-of-memory errors**, **caching**, **file formats**, and tuning a slow job. Good answers connect each concept to a real symptom you can see in the Spark UI.

| Concept | Short answer |
|---|---|
| Driver | Builds the plan, schedules tasks, collects results |
| Executor | JVM process on a worker that runs tasks and caches data |
| Job, stage, task | An action starts a job; shuffles split it into stages; each stage has one task per partition |
| Lazy evaluation | Transformations build a plan; actions run it, so the optimizer sees the whole query |
| Narrow versus wide | Narrow (map, filter) needs no data movement; wide (groupBy, join) needs a shuffle |
| Shuffle | Redistributing data across executors by key: disk, network and serialization cost |
| Broadcast join | Copy a small table to every executor to avoid shuffling the large one |
| AQE | Runtime re-optimization: coalesce partitions, switch joins, split skew |
| repartition versus coalesce | repartition shuffles to any number; coalesce only merges without a full shuffle |
| cache and persist | Keep reused data in memory or disk; remember to unpersist |

**How to answer Spark questions**

- Explain the mechanism in two sentences, then give the symptom and the fix
- Use numbers: "a 300 GB shuffle with 200 partitions gives 1.5 GB per task, which spills"
- Mention what you would check in the Spark UI

## Questions

1. Explain what happens when you run a Spark job.
1. What is the difference between a transformation and an action?
1. What causes a shuffle, and how do you reduce it?
1. How does a broadcast join work, and when should you not use it?
1. One task takes 30 minutes while others take seconds. What do you do?
1. Your job fails with out-of-memory errors. What do you check?
1. repartition or coalesce before writing files?
1. Why are Python UDFs slow, and what are the alternatives?
1. How do you choose the number of shuffle partitions?

## Answers

**1. What happens when you run a job?**

**Strong answer:** The driver turns the DataFrame code into a logical plan, Catalyst optimizes it and picks a physical plan. When an action is called, the DAG scheduler splits the plan into stages at shuffle boundaries, and each stage runs one task per partition on executors. Shuffle output is written to local disk and read by the next stage. Results go back to the driver or are written to storage.

**2. Transformations and actions.**

**Strong answer:** Transformations (select, filter, join, groupBy) are lazy and return a new DataFrame; actions (count, collect, write, show) trigger execution. Laziness lets the optimizer push filters down and prune columns before reading.

**3. Shuffles.**

**Strong answer:** Wide operations need all rows with the same key on one executor: groupBy, join (unless broadcast), distinct, orderBy, repartition. Reduce shuffles by filtering and selecting columns first, broadcasting small tables, pre-aggregating, bucketing tables joined repeatedly, and avoiding unnecessary repartitions.

**4. Broadcast joins.**

**Strong answer:** The small table is collected and sent to every executor, so each partition of the large table joins locally without a shuffle. Do not broadcast tables that do not fit comfortably in executor and driver memory; the default automatic threshold is 10 MB, and AQE can switch to a broadcast at runtime when the real size is small.

**5. One slow task.**

**Strong answer:** That is skew or one huge unsplittable file. In the Spark UI compare the max task input with the median. Fixes: enable AQE skew join, salt the hot key, filter NULL keys that cannot match, broadcast the other side, or process the hot keys separately.

**Python: why salting works (plain Python simulation)**

```python
from collections import Counter

keys = ["us"] * 9000 + ["de"] * 600 + ["fr"] * 400
plain = Counter(keys)
salted = Counter((k, i % 10) if k == "us" else (k, 0) for i, k in enumerate(keys))
print(max(plain.values()), max(salted.values()))
```

**Output:** 9000 900. The largest task shrinks ten times; the small side of a join must be duplicated for each salt value.

**6. Out-of-memory errors.**

**Strong answer:** Find out whether the driver or an executor failed. Driver: collect, toPandas, a big broadcast. Executor: oversized or skewed partitions, large broadcasts, caching too much, Python worker memory (raise memory overhead). Fix the data distribution first, then memory settings.

**7. repartition or coalesce?**

**Strong answer:** coalesce(n) reduces partitions without a full shuffle, which is cheap but can leave uneven, large partitions and reduce parallelism of the preceding stage. repartition(n) shuffles to evenly sized partitions. Before writing, coalesce is fine for a small reduction; repartition by the partition column avoids many small files per folder.

**8. Python UDFs.**

**Strong answer:** Each row is serialized from the JVM to a Python worker and back, and the optimizer cannot see inside the function. Use built-in functions first, then pandas UDFs, which use Arrow to transfer whole batches.

**9. Number of shuffle partitions.**

**Strong answer:** Shuffle size divided by about 100 to 200 MB, and at least a few times the number of cores. The default 200 is too low for terabytes. With AQE, start high and let it coalesce.

**Python: the calculation**

```python
import math

shuffle_gb, target_mb, cores = 800, 128, 320
parts = math.ceil(shuffle_gb * 1024 / target_mb)
print(parts, parts // cores)
```

**Output:** 6400 20. About 6,400 partitions, 20 waves of tasks on 320 cores.

## Mistakes to Avoid

- Answering "add more executors" to every performance question
- Confusing repartition and coalesce
- Calling collect on large data in examples
- Not mentioning the Spark UI when asked how you would debug
- Saying caching always helps

## Practice Log

| Date | Question | Answer quality from 1 to 5 | Gap | Next step |
|---|---|---|---|---|
| example | Explain a shuffle | 3 | Could not explain spill | Reread memory management page |

## Links

- Spark Tuning Checklist
- Shuffles and Data Skew
- Architecture: Driver, Executors, Cluster Manager
