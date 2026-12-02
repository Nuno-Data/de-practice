# XComs, Variables and Parameters

## Summary

Use **XCom** for small values between tasks, **Variables** for shared configuration, and **Params** for validated run input. Store data and secrets elsewhere.

## Key Concepts

| Feature | Scope | Good use |
|---|---|---|
| XCom | Task instance and run | Path, ID or count |
| Variable | Environment | Low-risk shared setting |
| Param | DAG and run | User input |
| Connection | External system | Managed access |
| Template | Task run | Runtime values |

- Pass a reference to large data
- Keep run-changing values out of module-level code

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Data handoff | S3 reference | Cloud Storage reference |
| Configuration | Parameter Store or Airflow Variables | Parameter Manager or Airflow Variables |
| Secret | Secrets Manager | Secret Manager |

## Examples

**Python: pass a reference, not the dataset**

```python
message = {"uri": "s3://my-bucket/orders/run=r1", "rows": 1_000_000, "checksum": "abc123"}
print(len(str(message)) < 500, message["uri"])
```

**Output:** True and the object URI

**Python: validate run parameters**

```python
from datetime import date

def validate(params):
    start, end = date.fromisoformat(params["start"]), date.fromisoformat(params["end"])
    if start >= end:
        raise ValueError("start must be before end")
    if (end - start).days > 31:
        raise ValueError("range is too large")
    return start, end

print(validate({"start": "2026-01-01", "end": "2026-02-01"}))
try:
    validate({"start": "2026-02-01", "end": "2026-01-01"})
except ValueError as error:
    print(error)
```

**Output:** the two dates, then start must be before end

**Airflow parameters and XCom**

```text
from airflow.sdk import Param, dag, task
from pendulum import datetime

@dag(
    start_date=datetime(2026, 1, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    params={"region": Param("north", type="string", enum=["north", "south"])},
)
def parameter_example():
    @task
    def extract(params=None):
        return {"uri": f"s3://my-bucket/raw/{params['region']}/run.json", "rows": 25}

    @task
    def load(result):
        print(result["uri"], result["rows"])

    load(extract())

parameter_example()
```

**Read a Variable inside a task**

```text
from airflow.sdk import Variable, task

@task
def read_setting():
    return Variable.get("sales_batch_size", default=1000)
```

## Common Pitfalls

- Passing a DataFrame through XCom
- Storing passwords in Variables without a secret backend
- Reading Variables at module level
- Trusting user parameters without validation

## Interview Questions

**1. What belongs in XCom?**

Small serializable metadata such as paths, IDs and counts.

**2. Variable or Param?**

A Variable is shared configuration. A Param is input to a DAG run.

**3. How do you pass large data?**

Write it to durable storage and pass its reference.

## Links

- API Ingestion
- Secrets Management
