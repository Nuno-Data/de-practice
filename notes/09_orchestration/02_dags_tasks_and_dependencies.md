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

## Deep Dive

**Why directed and acyclic**

Directed, because order matters. Acyclic, because a circle has no first task. If you feel that you need a loop, you usually want a retry, a mapped task, or a new run that starts later. The graph gives two gifts: what can run in parallel, and what is affected by a failure.

**Dependencies should be true**

Each arrow says that B cannot be right without A. An arrow that exists only because someone wanted order makes the pipeline slower. A missing arrow, where B reads a table that A writes, is worse: it works for months because A is usually faster. Look for shared tables and files that have no arrow.

**The critical path**

The total time is the longest dependent chain, not the sum of tasks. If extraction takes 10, three loads take 20, 30 and 50, and a report takes 5, the total with enough workers is 65. Making the 20-minute load faster changes nothing. Making the 50-minute one faster helps until it becomes 30. Always optimize on the critical path.

**Trigger rules, and the danger in them**

The default is that all upstream tasks must succeed. Other rules allow cleanup after failure or continuing after a branch. The typical accident: a final task with the rule all_done succeeds, and the run shows success although a step failed, because the state of a run is decided by its last tasks. Keep notification and cleanup separate, and let a real failure reach the end.

**Skips travel**

With branching, the path not chosen is skipped. A task that joins both paths would be skipped too under the default rule, since one of its upstream tasks was skipped. The rule "none failed, at least one success" handles it. Interviewers like this because everyone who used branching has met it.

**Idempotent, atomic, independent**

Idempotent: a repeat has the same effect. Atomic: either the complete result appears or none. Independent: a task does not rely on files left on a worker's local disk, since the next task may run on another machine. Write intermediate results to shared storage with a run ID in the path.

**What flows between tasks**

Pass references: a path, a table name, a partition. The data stays in storage. This makes it inspectable, reusable and restartable. If a result only exists in the memory of a process, you cannot rerun the second task alone.

**Cross-DAG dependencies**

When one DAG needs another's result, options are a sensor that waits, an explicit trigger, or data-aware scheduling on an asset. Time-based assumptions between teams break silently. Sensors need matching dates. Triggers couple the producer to the consumers. Assets express the truth: I need this data.

**Setup and teardown**

A cluster that is created, used and destroyed needs teardown even if the work fails, and a failed work task must still make the run fail. Some tools have explicit support. Otherwise the trigger rules must be designed with care, and a separate cleanup should find forgotten resources.

**Size of the graph**

A DAG with a thousand tasks is hard to read and slow to parse. Group tasks, split by ownership or use mapping. Humans need to find the failed step within a minute.

**The critical path and the hidden success**

```python
minutes = {"extract": 10, "load_a": 20, "load_b": 30, "load_c": 50, "report": 5}
upstream = {"extract": [], "load_a": ["extract"], "load_b": ["extract"], "load_c": ["extract"], "report": ["load_a", "load_b", "load_c"]}

def total(minutes):
    finish = {}
    for task in minutes:
        finish[task] = minutes[task] + max((finish[u] for u in upstream[task]), default=0)
    return max(finish.values())

print(total(minutes), total({**minutes, "load_a": 1}), total({**minutes, "load_c": 25}))
states = {"load": "failed", "cleanup": "success"}
leaves = ["cleanup"]
print(all(states[x] == "success" for x in leaves))
```

**Output:** 65 65 45, then True: judged only by its last task, a run with a failed load looks successful.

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

## Interview Answers in Depth

**What makes a good task?**

**Strong answer:** One clear purpose, explicit inputs and outputs, idempotent and atomic effect, a timeout, safe retry, and a size where a restart makes sense. It exchanges references, not large data, and depends on nothing local.

**Your DAG is green, but data is missing. How can that be?**

**Strong answer:** The final task may use a rule that ignores failure, an error was swallowed, an empty input counted as success, or a task was skipped by a branch. I look at the state of all tasks, and add checks on row counts and freshness before publication.

**Trap:** trusting the run state alone.

**How do you make a DAG finish earlier?**

**Strong answer:** I find the critical path, check waiting time for workers and pools as well as run time, remove false dependencies, split or optimize the longest task, and balance the load on shared systems. I verify with run history.

**Follow-up: what if tasks wait in the queue?** Then capacity or pool limits are the problem, not the work itself.

## Links

- Writing Airflow DAGs
- Pipeline Performance and Parallelism
