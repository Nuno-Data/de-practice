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

## Deep Dive

**Four kinds of information**

What this run is: interval and parameters. What a previous task found: XCom. What the environment is: configuration and Variables. How to get access: connections and secrets. Most bad designs put information in the wrong one. A date in a Variable makes reruns wrong. A password in a Variable is a leak. A DataFrame in XCom is a memory problem.

**XCom is a message, not a storage**

By default values are stored in the metadata database. A 50 MB result for 1,000 runs is 50 GB in the heart of the system. Pass a path and a row count. Custom XCom backends can put large values in object storage, which helps, yet you then own retention, access and cleanup. Even so, data that matters should be a named dataset with an owner.

**XCom and retries**

When a task is run again, its earlier XCom is cleared so that downstream does not read a stale value. If you clear only the downstream task, it reads the existing XCom of the last success. Values should be deterministic for the interval, so both agree.

**Serialization and safety**

JSON is the sensible default. Pickle allows arbitrary code on reading and depends on versions. Custom types need registered serialization. Dates need explicit formats.

**Variables: rare and slow-changing**

Each read at the top level of a DAG file is a database query on every parse. With 300 files and several reads each that is a constant load. Read within the task or a template. A Variable changed in the interface changes behavior without review, history or test: prefer configuration in the repository for anything that affects results.

**Params: an interface for people**

A manual run with parameters needs validation, types, defaults and limits: from a list of regions, a date range of at most 31 days. Treat values as untrusted input. If they go into SQL as text, someone can change the statement. Use query parameters, and an allow list for names.

**Precedence**

Values can come from defaults, DAG params, trigger configuration and templates. Log the final resolved configuration at the beginning of the run, without secrets. Then you can answer later why the run behaved differently.

**Reproducibility test**

Can I repeat the run of 3 March and get the same result? If it depends on Variables that changed since, no. Save the resolved configuration and code version with the output.

**Environment differences**

The same DAG runs in development, test and production with different project, bucket and connection names. Take these from environment configuration with the same keys, and do not write if env == "prod" in tasks.

**Secrets in logs**

Masking covers known secrets in many cases, but not a token built by concatenation or encoded. Do not print request headers or complete connection objects.

| Value | Where it belongs |
|---|---|
| Data interval | Run context |
| Output path | Calculated, passed in XCom |
| Row count | XCom and run metadata |
| Bucket per environment | Environment configuration |
| Password | Secret backend |
| Threshold for quality | Versioned configuration |
| Region for one manual run | Validated Param |

This table answers most questions on the topic.

**Why a Variable breaks a rerun**

```python
variables = {"process_date": "2026-01-05"}

def bad():
    return f"reads {variables['process_date']}"

def good(run):
    return f"reads {run['interval_start']}"

rerun = {"interval_start": "2026-01-01"}
print(bad(), "|", good(rerun))
```

**Output:** reads 2026-01-05 | reads 2026-01-01. A rerun of 1 January with the Variable reads the wrong day.

**Validate a parameter before use**

```python
from datetime import date

REGIONS = {"north": "sales_north", "south": "sales_south"}

def resolve(params):
    start, end = (date.fromisoformat(params[k]) for k in ("start", "end"))
    if not 0 < (end - start).days <= 31:
        raise ValueError("range must be 1 to 31 days")
    if params["region"] not in REGIONS:
        raise ValueError("unknown region")
    return REGIONS[params["region"]], (start, end)

print(resolve({"start": "2026-01-01", "end": "2026-01-08", "region": "north"})[0])
for bad in ({"start": "2026-01-01", "end": "2027-01-01", "region": "north"}, {"start": "2026-01-01", "end": "2026-01-02", "region": "x; DROP"}):
    try:
        resolve(bad)
    except ValueError as error:
        print(error)
```

**Output:** sales_north, then range must be 1 to 31 days, then unknown region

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

## Interview Answers in Depth

**How do you pass data between tasks?**

**Strong answer:** Small metadata through XCom, such as a path, ID or count. The data goes to durable storage with the run or interval in its location. This keeps the metadata database healthy, and makes each task restartable and inspectable.

**Trap:** returning a DataFrame since it worked with a small one.

**Variable, Param or XCom?**

**Strong answer:** Variable for slow-changing environment settings, read at run time. Param for validated input of one run. XCom for results between tasks in a run. Secrets go to a secret backend. Data dates come from the run context.

**How do you make a run reproducible?**

**Strong answer:** It depends only on its interval, versioned code and configuration, and identified inputs. I store the resolved configuration, code version and input versions with the output, and I do not read mutable Variables or the clock.

## Links

- API Ingestion
- Secrets Management
