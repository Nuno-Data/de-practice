# Performance Tuning Method

## Summary

Performance work is a **loop**: define the goal in numbers, **measure** a baseline, find the **one biggest bottleneck**, change one thing, measure again, and stop when the goal is met. Guessing and changing many settings at once wastes time and hides what helped.

## Key Concepts

| Step | What to do | Output |
|---|---|---|
| 1. Goal | Turn "too slow" into a target: runtime, latency percentile, cost per run | "Daily job under 30 minutes, p95 query under 5 seconds" |
| 2. Baseline | Measure several runs on realistic data | Median and spread of runtime, rows, bytes, cost |
| 3. Profile | Find where time goes: stages, operators, waits | The single largest contributor |
| 4. Hypothesis | Explain why that part is slow | "The join shuffles 400 GB because it is not broadcast" |
| 5. Change one thing | Smallest change that tests the hypothesis | One commit or one setting |
| 6. Measure again | Same data, same conditions | Speed-up and any side effects |
| 7. Stop or repeat | Goal met, or next bottleneck | A short write-up of what changed |

**Rules of thumb**

- Do less work first: read fewer bytes, move fewer rows, skip unneeded steps
- Then do the work better: better joins, better layout, better parallelism
- Add hardware last, because it costs money every day
- Amdahl's law: speeding up a part that takes 10 percent of the time can save at most 10 percent

**Which numbers to watch**

- Wall-clock time, CPU time, bytes read, bytes shuffled or spilled, rows in and out of each step
- Latency percentiles (p50, p95, p99), not only averages
- Cost per run or per query, and cost per useful output

## Deep Dive

**Why a method beats tricks**

Most tuning time is wasted on changes that do not touch the real bottleneck. A senior engineer can explain how they found the problem, not just which setting they changed. Interviewers ask "a job got slow, what do you do?" to see whether you measure first, reason about causes, and stop when the goal is met. The method below works for SQL, Spark, Python and whole pipelines.

**Define the goal and the budget**

"Make it faster" has no end. Agree on a measurable target that comes from a real need: the daily mart must be ready by 07:00, so the job must finish in 40 minutes; the dashboard must answer in under 3 seconds at p95 with 50 users. Add a cost constraint, because doubling the cluster is always an option and almost never the best one. The target also tells you when to stop.

**Build a trustworthy baseline**

Run the job several times on production-like data and record the median, the spread, input rows and bytes, and cost. Cloud systems are noisy: shared hardware, caches, autoscaling and other tenants change timings by 10 to 30 percent. A "20 percent speed-up" from one run each is often noise. Write down the conditions: cluster size, data date, cache state, code version.

**Profile, then form one hypothesis**

Break the runtime into parts: stages in the Spark UI, operators in a query profile, tasks in the orchestrator, functions in a Python profiler. Look for the biggest part and ask why it is big. Good hypotheses are specific and testable: "the join between events and users shuffles 400 GB because users is 30 MB but the statistics say 3 GB, so it is not broadcast". Bad hypotheses are vague: "Spark is slow".

**Order of fixes**

First do less work: filter early, read fewer columns, prune partitions, process incrementally, drop unused outputs. Then do the same work better: better join strategy, fix skew, better file layout, vectorized functions instead of UDFs. Then use resources better: parallelism, partition counts, memory settings. Hardware comes last, because it costs money every day and hides problems that come back when data grows.

**Measure the change and its side effects**

Compare against the baseline with the same data and conditions. Check side effects: higher memory, more small files, higher cost, a different result. A fast but wrong job is a regression, so compare row counts and checksums of the output. Record the result in a short note or the pull request: problem, evidence, change, before and after. That note is also your interview story.

**Know when to stop**

Once the target is met, stop. Further gains cost engineering time and add complexity. Amdahl's law tells you the limit: if a step is 10 percent of the runtime, removing it completely saves 10 percent. Put alerts on runtime so you notice when the job slowly drifts back.

**Testing whether a speed-up is real**

```python
import statistics

before = [40.1, 42.3, 39.8, 41.0, 43.2]
after = [36.9, 38.1, 35.7, 37.4, 39.0]
gain = 1 - statistics.median(after) / statistics.median(before)
noise = (max(before) - min(before)) / statistics.median(before)
print(round(gain, 3), round(noise, 3), gain > noise)
```

**Output:** 0.088 0.083 True. A 9 percent gain is barely above the 8 percent run-to-run noise; more runs are needed before claiming it.

**Where the time limit is**

```python
shares = {"read": 0.15, "join": 0.55, "aggregate": 0.20, "write": 0.10}
best_if_join_free = 1 / (1 - shares["join"])
print(round(best_if_join_free, 2))
```

**Output:** 2.22. Even a join that took no time at all would make the job only 2.2 times faster; to go further, other steps must change too.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Query profiles | Redshift query plans and SYS views, Athena query stats | BigQuery execution details and INFORMATION_SCHEMA.JOBS |
| Spark profiles | Spark UI on EMR and Glue | Spark UI and history server on Managed Spark |
| Metrics | CloudWatch | Cloud Monitoring |

## Examples

**Python: a baseline with median and spread**

```python
import statistics

runs = [41.2, 39.8, 44.9, 40.5, 58.3]
print(statistics.median(runs), round(statistics.mean(runs), 1), max(runs) - min(runs))
```

**Output:** 41.2 44.9 18.5. One slow outlier pulls the mean up, so compare medians and look at the spread before claiming a speed-up.

**Python: Amdahl's law**

```python
def overall_speedup(part_share, part_speedup):
    return 1 / ((1 - part_share) + part_share / part_speedup)

print(round(overall_speedup(0.1, 10), 2), round(overall_speedup(0.7, 2), 2))
```

**Output:** 1.1 1.54. Making a 10 percent step ten times faster gives only 1.1 times overall; halving a 70 percent step gives 1.54 times.

## Common Pitfalls

- Tuning without a measured baseline or a target
- Changing several settings at once
- Testing on tiny sample data that behaves differently
- Optimizing a step that is not the bottleneck
- Ignoring cost when making something faster

## Interview Questions

**1. A job became slow. How do you approach it?**

Compare with a good run: input size, plan, stage times, skew, spills, cluster health and recent code changes; fix the largest difference first.

**2. Why change one thing at a time?**

So you know which change helped, and can roll back a change that hurt.

**3. What is Amdahl's law?**

The overall speed-up is limited by the share of time the improved part takes.

## Interview Answers in Depth

**Tell me about a time you made something faster.**

**Strong answer:** Use STAR with numbers. "Our daily orders pipeline took 2 hours and missed the 07:00 SLA twice a week. I measured stage times in the Spark UI and found that 60 percent was one join with a 2 GB shuffle per customer segment, skewed on a test customer. I filtered test data before the join and broadcast the small dimension. Runtime fell to 35 minutes, cost fell by 60 percent, and I added a runtime alert."

**Follow-up: how did you know the result was still correct?** Row counts and sums of key measures before and after matched on three days of data, and the data tests passed.

**Trap:** answering with a list of settings you changed without saying how you found the problem.

**A job that took 20 minutes now takes 2 hours. What do you do?**

**Strong answer:** Compare a good run with a bad run: input size, code and configuration changes, plan, stage times, skew, spills, retries, cluster events and source system speed. A sudden change usually has one cause: data growth or a new hot key, a deployment, lost statistics, or a slow dependency.

**Follow-up: input size is unchanged.** Then look at the plan and the code diff, and at infrastructure such as lost executors, spot interruptions or a smaller cluster.

## Links

- Finding Bottlenecks
- Performance and Memory Profiling
