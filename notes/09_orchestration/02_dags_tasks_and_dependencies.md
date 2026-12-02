# DAGs, Tasks and Dependencies

## Summary

A DAG is a **directed acyclic graph** of tasks and dependencies. It shows what can run together and what must wait.

## Key Concepts

| Term | Meaning |
|---|---|
| Upstream | Must be considered first |
| Downstream | Depends on earlier work |
| Fan-out | One task leads to several |
| Fan-in | Several tasks lead to one |
| Trigger rule | Condition for starting |
| Critical path | Longest dependent path |

- Tasks should have clear inputs, outputs and recovery behavior
- Dependencies control order, but do not automatically move large data

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| DAG | MWAA | Managed Service for Apache Airflow |
| State graph | Step Functions | Workflows |
| Parallel work | Step Functions Parallel and Map | Workflows parallel steps |

## Examples

**Python: find parallel waves**

```python
from graphlib import TopologicalSorter

graph = {"orders": {"start"}, "customers": {"start"}, "join": {"orders", "customers"}}
sorter = TopologicalSorter(graph)
sorter.prepare()
while sorter.is_active():
    ready = sorted(sorter.get_ready())
    print(ready)
    sorter.done(*ready)
```

**Output:** start, then customers and orders, then join

**Python: detect a cycle**

```python
from graphlib import CycleError, TopologicalSorter

try:
    TopologicalSorter({"a": {"b"}, "b": {"a"}}).prepare()
except CycleError:
    print("cycle found")
```

**Output:** cycle found

**Python: find the critical path**

```python
tasks = {"extract": (5, []), "orders": (10, ["extract"]), "customers": (3, ["extract"]), "publish": (2, ["orders", "customers"])}
finish = {}
for name, (minutes, parents) in tasks.items():
    finish[name] = minutes + max((finish[parent] for parent in parents), default=0)
print(finish["publish"])
```

**Output:** 17 minutes when all independent work can run in parallel

**Airflow dependencies**

```text
from airflow.sdk import chain, dag, task
from pendulum import datetime

@dag(start_date=datetime(2026, 1, 1, tz="UTC"), schedule=None, catchup=False)
def dependencies():
    @task
    def start():
        pass

    @task
    def orders():
        pass

    @task
    def customers():
        pass

    @task(trigger_rule="all_success")
    def publish():
        pass

    chain(start(), [orders(), customers()], publish())

dependencies()
```

## Common Pitfalls

- Creating hidden dependencies through shared files
- Making everything sequential
- Using too many tiny tasks
- Choosing a trigger rule that hides failure

## Interview Questions

**1. Why must a DAG be acyclic?**

A cycle has no valid order in which every dependency is complete.

**2. Fan-out or fan-in?**

Fan-out starts several branches. Fan-in combines them.

**3. What makes a good task?**

A clear, restartable unit with explicit inputs and outputs.

## Links

- Writing Airflow DAGs
- Pipeline Performance and Parallelism
