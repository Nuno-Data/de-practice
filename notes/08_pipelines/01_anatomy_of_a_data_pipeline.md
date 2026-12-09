# Anatomy of a Data Pipeline

## Summary

A data pipeline moves and transforms data from sources to users. A reliable one has clear **inputs, outputs, state, ownership and recovery**, not just code that runs.

## Key Concepts

| Part | Question it answers |
|---|---|
| Trigger | When does it start? |
| Extract | What data is read? |
| Validate | Is it acceptable? |
| Transform | What rules apply? |
| Load | How is it published? |
| State | What has already been done? |
| Monitor | Is it correct and on time? |

- The **control plane** decides and records work, while the **data plane** moves and transforms data
- Keep business rules separate from input and output

## Deep Dive

**A pipeline is a promise, not a script**

A script moves data once, while you watch. A pipeline promises that the right data will be in the right place, on time, every day, while nobody watches. The code that moves data is perhaps a third of the work. The rest is knowing what was already done, noticing when something is wrong, and recovering without making it worse. If you describe a pipeline in an interview only as extract, transform and load, you describe the easy part.

**The five questions every pipeline must answer**

1. What data is in this run? The boundary
1. What has been done already? The state
1. Is the data acceptable? The quality gate
1. When does the result become visible? The publication
1. What happens if it fails at any point? The recovery

Walk through any pipeline with these questions and its weaknesses appear quickly. A common one: the state is saved before the data is published, so a crash in between loses a day forever.

**Control plane and data plane**

The control plane knows about runs, schedules, dependencies, parameters and status. The data plane reads and transforms the bytes. Keeping them separate means that an orchestrator with two small servers can coordinate a thousand-node job, and that you can replace the engine without rewriting the schedule. Processing data inside the orchestrator mixes them, and then a large file can stop every other pipeline.

**State: the most underestimated part**

State may be a watermark, a list of processed files, a Kafka offset or a table of completed partitions. Three properties matter. It must be durable, so a restart does not forget. It must be updated together with the data, or after it, never before. And it must be possible to change deliberately, so you can reprocess. If the data and its state live in the same database, one transaction solves the hardest case. If they do not, order the operations so that a crash causes repetition rather than loss, and make repetition harmless.

**Failure at every step**

Imagine the process being killed at each line. During extraction: nothing was published, so rerun. After writing staging: staging must be overwritten or identified by run, or the rerun will mix two attempts. After publication but before state is saved: the run repeats, so publication must be idempotent. This thought experiment, kill it anywhere, is the best design review you can do.

**Publication should be one moment**

Readers should see either the old result or the complete new one. Techniques include a database transaction, a partition replacement, swapping a view or table name, or a table-format commit. Writing files one by one into a folder that people read gives them half-finished data for minutes.

**Metadata to record for each run**

Run ID, code version, start and end, input boundary or versions, rows read, accepted and rejected, output location, and status. With this you can answer which code produced this number and from which input, months later. Without it, every investigation begins with archaeology.

**Reconciliation closes the loop**

A green status means that the code did not raise an error. It does not mean the data is right. Read 10,000, loaded 9,700, rejected 250: where are the other 50? A pipeline that balances its counts and compares totals with the source finds problems that no exception reports.

**Latency is a chain**

If data must be ready at 8:00, work backwards: source closes at 2:00, arrives by 3:30, processing takes 90 minutes, checks 15, with time for one retry. You have about an hour of slack. This calculation tells you when to alert: not at 8:00, but when the remaining time is less than a normal run.

**Kill it anywhere**

```python
def run(crash_after=None, target=None, state=None):
    target, state = dict(target or {}), dict(state or {"done": set()})
    steps = ["publish", "save_state"]
    for step in steps:
        if step == "publish" and "d1" not in state["done"]:
            target["d1"] = 100
        if step == "save_state":
            state = {"done": state["done"] | {"d1"}}
        if crash_after == step:
            return target, state
    return target, state

target, state = run(crash_after="publish")
target, state = run(target=target, state=state)
print(target, state)
```

**Output:** {'d1': 100} {'done': {'d1'}}. A crash between publication and state causes a repeat, and replacing the partition makes the repeat harmless.

## AWS and GCP

| Part | AWS | GCP |
|---|---|---|
| Trigger | EventBridge, MWAA | Cloud Scheduler, Managed Service for Apache Airflow |
| Process | Glue, EMR, Lambda | Dataflow, Managed Service for Apache Spark, Cloud Run |
| Store | S3, Redshift | Cloud Storage, BigQuery |
| Monitor | CloudWatch | Cloud Monitoring, Cloud Logging |

## Examples

**Python: separate the parts**

```python
def extract():
    return [{"id": 1, "total": "20"}, {"id": 2, "total": "bad"}]

def transform(rows):
    good, rejected = [], []
    for row in rows:
        try:
            good.append({"id": row["id"], "total": int(row["total"])})
        except ValueError:
            rejected.append(row)
    return good, rejected

def load(rows, target):
    target.update({row["id"]: row for row in rows})

target = {}
good, rejected = transform(extract())
load(good, target)
print(target, len(rejected))
```

**Output:** {1: {'id': 1, 'total': 20}} 1

**SQL: record every run**

```sql
CREATE TABLE pipeline_runs (
    run_id TEXT PRIMARY KEY,
    status TEXT NOT NULL CHECK (status IN ('running', 'succeeded', 'failed')),
    rows_read INTEGER,
    rows_loaded INTEGER,
    rows_rejected INTEGER
);
INSERT INTO pipeline_runs (run_id, status) VALUES ('r1', 'running');
UPDATE pipeline_runs
SET status = 'succeeded', rows_read = 10, rows_loaded = 9, rows_rejected = 1
WHERE run_id = 'r1';
SELECT run_id, rows_read = rows_loaded + rows_rejected AS balanced FROM pipeline_runs;
```

**Result:** r1 is balanced, because 10 equals 9 plus 1.

## Common Pitfalls

- Treating a successful exit as proof of correct data
- Hiding state in a local variable
- Having no owner
- Mixing every responsibility in one script

## Interview Questions

**1. What makes a pipeline production-ready?**

Clear contracts, tests, safe reruns, monitoring, security, ownership and recovery.

**2. What metadata would you store?**

Run ID, status, times, source position, counts, rejects and code version.

**3. Control plane or data plane?**

The control plane coordinates. The data plane processes the data.

## Interview Answers in Depth

**Describe a pipeline you built, end to end.**

**Strong answer structure:** Start with the decision it supports and the freshness needed. Then source and volume, ingestion method, storage layers, transformations and grain, quality checks, publication, orchestration, monitoring and cost. Explain one difficult decision and its trade-off, one failure and how you recovered, and a measured result. Finish with what you would improve. Use your own project and real numbers.

**Follow-up: what happens if it fails halfway?** Describe state, idempotency and publication. This is the question they really want answered.

**Trap:** a list of tools with no reason for any of them.

**What makes a pipeline production-ready?**

**Strong answer:** It can be rerun safely, its inputs and outputs have contracts, quality is checked before publication, results become visible atomically, it is observable, access is minimal, it has an owner and a runbook, and its recovery has been tested. I would also mention reconciliation, because success of the job is not correctness of the data.

**Where do you store pipeline state?**

**Strong answer:** As close to the output as possible, so both commit together. If that is not possible, I save state only after the output is durable, and I make the output idempotent so a repeat is safe. I keep state inspectable and resettable for backfills.

## Links

- The Data Engineering Lifecycle
- What Orchestration Solves
