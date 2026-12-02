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

## Links

- The Data Engineering Lifecycle
- What Orchestration Solves
