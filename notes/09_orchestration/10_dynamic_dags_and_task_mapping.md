# Dynamic DAGs and Task Mapping

## Summary

Dynamic patterns create work from configuration or runtime data. Use **task mapping** for variable inputs in one run, and generate DAGs only from stable, controlled configuration.

## Key Concepts

| Pattern | When work is known |
|---|---|
| Loop of tasks | DAG parse time |
| Generated DAGs | DAG parse time |
| Task mapping | Run time |
| Dynamic task group | Run time, for several steps |

- **partial** holds constant arguments
- **expand** maps changing arguments
- Limit mapped items and active tasks

## Deep Dive

**When do you know the work?**

If you know it when writing code, use ordinary tasks. If it is in a configuration file that changes by review, generate tasks or DAGs at parse time. If it is only known during the run, such as the files that arrived, use task mapping. Choosing by this question prevents most mistakes.

**Generating at parse time**

A loop over a list creates tasks. The list must be stable and local: a file in the repository. If it comes from a database or API, each parse depends on it, and if it returns an empty list during an outage, all your tasks disappear from the interface along with their schedule. That is a real incident.

**Task mapping**

expand creates one task instance per element at run time. Each has its own log, retry and state, so one bad file can be repeated alone. partial gives the arguments that are constant. The number of instances can differ each run, and the history shows them by index.

**Index or name?**

By default a mapped instance is identified by its position. If the list is in a different order on a rerun, index 3 is another file. Sort the list, and use a display name based on the element. Persist the list for the run, so that a retry sees the same.

**Fan-out needs limits**

5,000 files as 5,000 task instances put load on the scheduler and database, and start-up time dominates when each takes 2 seconds. Combine into 50 batches of 100. Limit active mapped tasks to protect the source. There is a configured maximum for map length, and exceeding it makes the task fail.

**The right number of pieces**

Suppose start-up costs 10 seconds and each file 2 seconds, with 20 workers. 5,000 instances take 5,000 x 12 / 20 = 3,000 seconds. 100 batches of 50 take 100 x 110 / 20 = 550. Fewer pieces mean less overhead, and a larger piece to repeat on failure. It is a compromise with a calculation, which is a good thing to show.

**Reduce step**

A downstream task can receive all results. They arrive through XCom, so return only counts or paths. If some instances failed, decide with a trigger rule whether the reduce step runs, and record which are missing.

**Partial failure policy**

20 of 1,000 files are corrupt. Fail all, publish the 980 with a warning, or wait? Define a threshold and make the missing list visible. Silent partial success is the worst of the three.

**Zero elements**

Mapping over an empty list skips the task, and by default downstream ones. Is an empty input normal or a sign of failure? Decide explicitly.

**Many DAGs from one file**

It shares code and makes parsing heavy, and an error in one definition removes all. Isolate errors for each configuration, test generation in CI, and keep stable IDs. With hundreds of them, consider generating static files in CI and deploying these, so that the scheduler reads simple files.

**Deletion**

When a configuration entry is removed, its DAG disappears with its history being hard to find. Deactivate first, document, remove later.

**Alternatives**

If the mapping only spreads data processing, an engine such as Spark may do it better in a single task. Use mapping when items need separate visibility, retries or ownership.

**How many pieces?**

```python
import math

def seconds(files, batch, workers=20, start=10, each=2):
    tasks = math.ceil(files / batch)
    return math.ceil(tasks / workers) * (start + each * batch)

print({b: seconds(5000, b) for b in (1, 10, 50, 250)})
```

**Output:** {1: 3000, 10: 750, 50: 550, 250: 510}. Beyond 50 the gain is small, while a failed piece becomes five times larger.

**Stable order for a stable index**

```python
first, second = ["b.csv", "a.csv"], ["a.csv", "b.csv"]
print(first[0] == second[0], sorted(first)[0] == sorted(second)[0])
```

**Output:** False True

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Mapped work | MWAA, Step Functions Map | Managed Service for Apache Airflow, Workflows |
| Large parallel processing | Step Functions Distributed Map, EMR | Dataflow, Managed Service for Apache Spark |

## Examples

**Python: turn configuration into work**

```python
configurations = [{"name": "orders", "enabled": True}, {"name": "old", "enabled": False}, {"name": "customers", "enabled": True}]
jobs = sorted(item["name"] for item in configurations if item["enabled"])
print(jobs)
```

**Output:** ['customers', 'orders']

**Python: group many files into batches**

```python
from itertools import batched

files = [f"part-{n}" for n in range(7)]
print([list(batch) for batch in batched(files, 3)])
```

**Output:** three batches with 3, 3 and 1 files

**Python: partial and expand idea**

```python
from functools import partial

def process(path, mode):
    return f"{mode}:{path}"

mapped = partial(process, mode="validate")
print(list(map(mapped, ["a", "b"])))
```

**Output:** ['validate:a', 'validate:b']

**Airflow task mapping**

```text
from airflow.sdk import dag, task
from pendulum import datetime

@dag(start_date=datetime(2026, 1, 1, tz="UTC"), schedule=None, catchup=False)
def mapped_files():
    @task
    def list_files():
        return ["a.parquet", "b.parquet"]

    @task(max_active_tis_per_dag=5)
    def process(path, mode):
        return {"path": path, "mode": mode, "rows": 10}

    @task
    def summarize(results):
        print(sum(result["rows"] for result in results))

    summarize(process.partial(mode="validate").expand(path=list_files()))

mapped_files()
```

**Generate controlled DAGs**

```text
from airflow.sdk import dag, task
from pendulum import datetime

def create(source):
    @dag(dag_id=f"load_{source}", start_date=datetime(2026, 1, 1, tz="UTC"), schedule="@daily", catchup=False)
    def pipeline():
        @task
        def load():
            print(source)

        load()

    return pipeline()

for source in ["orders", "customers"]:
    globals()[f"load_{source}"] = create(source)
```

## Common Pitfalls

- Querying a database while generating DAGs
- Creating an unlimited number of mapped tasks
- Generating unstable DAG or task IDs
- Returning large mapped results

## Interview Questions

**1. Dynamic DAG or task mapping?**

Dynamic DAGs are created while parsing. Task mapping creates instances at run time.

**2. partial or expand?**

partial supplies constants. expand supplies changing values.

**3. When should mapping move to Spark?**

When scheduling and state overhead outweigh the benefit of separate tasks.

## Interview Answers in Depth

**When do you use dynamic task mapping?**

**Strong answer:** When the items are known only at run time, and each needs its own status and retry, for example files or tenants. I sort and save the list, batch small items, limit concurrency, return references and define the policy for partial failures.

**Trap:** mapping millions of rows.

**Your DAG list comes from a database. What is the risk?**

**Strong answer:** Each parse queries it. If it is slow or empty, DAGs vanish or parsing stops. I export the configuration to a versioned file through CI, validate it, and generate from that.

**3 of 500 mapped tasks failed. What should happen?**

**Strong answer:** It depends on the contract. I retry only those, compare with a threshold, and either hold publication or publish with the missing list visible. The completeness is recorded as data, and the owner is alerted.

**Follow-up: how do you rerun just them?** Clear the failed instances, as each is idempotent and writes its own partition or file.

## Links

- DAGs, Tasks and Dependencies
- Partitioning, Repartition and Coalesce
