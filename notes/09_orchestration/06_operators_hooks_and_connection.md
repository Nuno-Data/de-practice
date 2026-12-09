# Operators, Hooks and Connections

## Summary

**Operators** define tasks, **hooks** communicate with systems, and **connections** store endpoint and authentication settings. Prefer maintained provider packages.

## Key Concepts

| Item | Use |
|---|---|
| Operator | One task |
| Hook | Client used by task code |
| Connection | Managed access settings |
| Provider | Package of integrations |
| Template field | Value rendered for a run |
| Deferrable operator | Frees its worker while waiting |

- Keep secrets in a supported secret backend
- Pin compatible provider versions and use Airflow constraints

## Deep Dive

**Three levels of abstraction**

A connection says where and who. A hook knows how to speak to the system. An operator uses a hook to do one defined job as a task. A useful rule: choose a maintained operator if it does exactly what you need. Use a hook inside your own task if you need more control. Write a custom operator only when several DAGs repeat the same pattern.

**Submit and wait**

Most operators for heavy work do two things: submit a job to an external system, and wait for its end. Between them lies the danger. If the worker dies after submission, the job continues without an owner, and a retry submits a second one. Good operators use a deterministic job ID, so a second submission with the same ID is rejected or joined. Check whether the one you use does.

**What if you stop the task?**

Marking a task as failed in the interface should cancel the external job. It requires on_kill to be implemented, and the worker to be alive. Otherwise a Spark job keeps running and costs money, or writes while you rerun. Verify it for important systems.

**Deferrable operators**

While waiting three hours for a job, a normal operator uses a worker slot. A deferrable one gives the wait to the triggerer and releases the slot. With 100 long jobs this is the difference between 100 slots and nearly none. It needs a triggerer that runs and enough of its capacity.

**Connections and secrets**

Keep credentials in a secret backend such as AWS Secrets Manager, Google Secret Manager or Vault. Better is identity without a password: workload identity or an IAM role for the worker. Use one connection per purpose and environment, with minimum rights, and never use a personal account: when that person leaves, the pipelines stop.

**Who can use which connection?**

In a shared Airflow, anyone who can write a DAG may often use any connection. A DAG author then has the sum of all rights. Separate environments or per-team workers with their own identities if teams should not see each other's data. Interviewers with security interest ask this.

**Provider packages**

They release separately from Airflow core. An upgrade may rename parameters or change defaults. Use the constraints file, upgrade in a test environment, read the changes, and run representative DAGs.

**Hooks in your own code**

Open connections in the task, close them reliably, set timeouts, and use server-side operations: COPY, query jobs, transfers. A hook that fetches a million rows into a DataFrame on the worker is a common memory failure.

**Templated fields**

Only fields declared as templated are rendered. An expression in another field stays as literal text with braces, and you get a file named with them. Check the rendered view.

**Testing operators**

Test your own logic with a fake hook. Test integration in a sandbox. Test retry after submission and cancellation. Do not test that the vendor's operator works.

| Situation | Choose |
|---|---|
| Start a managed job | Provider operator, deferrable |
| Small custom API logic | Task with a hook |
| Different dependencies | Container operator |
| Move data between services | Native transfer, not the worker |
| Repeated company pattern | Custom operator |

Simplicity is a virtue here: fewer custom operators mean easier upgrades.

**Submitting safely twice**

```python
class Service:
    def __init__(self):
        self.jobs = {}
    def submit(self, job_id, sql):
        if job_id in self.jobs:
            return "attached"
        self.jobs[job_id] = sql
        return "started"

def job_id(dag, task, interval_start, version):
    return f"{dag}-{task}-{interval_start}-{version}"

service = Service()
key = job_id("sales", "build", "20260101", "v3")
print(service.submit(key, "SELECT 1"), service.submit(key, "SELECT 1"), len(service.jobs))
```

**Output:** started attached 1

## AWS and GCP

| Task | AWS provider | GCP provider |
|---|---|---|
| Warehouse SQL | Redshift integrations | BigQuery operators |
| Spark | EMR and Glue operators | Dataproc-named operators for Managed Service for Apache Spark |
| Object storage | S3 hook and operators | Cloud Storage hook and operators |
| Workflow | Step Functions operators | Workflows operators |

Provider classes may keep older product names after a service is renamed.

## Examples

**Python: use a small client interface**

```python
class MemoryWarehouse:
    def __init__(self):
        self.queries = []

    def execute(self, query):
        self.queries.append(query)

def refresh(warehouse):
    warehouse.execute("CALL refresh_sales()")

warehouse = MemoryWarehouse()
refresh(warehouse)
print(warehouse.queries)
```

**Output:** ['CALL refresh_sales()']

**BigQuery operator**

```text
from airflow.providers.google.cloud.operators.bigquery import BigQueryInsertJobOperator

load_sales = BigQueryInsertJobOperator(
    task_id="load_sales",
    gcp_conn_id="google_cloud_default",
    location="EU",
    configuration={
        "query": {
            "query": "CALL `project.dataset.load_sales`(@day)",
            "useLegacySql": False,
            "parameterMode": "NAMED",
            "queryParameters": [{
                "name": "day",
                "parameterType": {"type": "DATE"},
                "parameterValue": {"value": "{{ ds }}"},
            }],
        }
    },
)
```

Define this operator inside a DAG.

**PostgreSQL hook inside a task**

```text
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.sdk import task

@task
def count_orders():
    rows = PostgresHook(postgres_conn_id="warehouse").get_first("SELECT COUNT(*) FROM orders")
    return rows[0]
```

**Trigger Glue**

```text
from airflow.providers.amazon.aws.operators.glue import GlueJobOperator

clean = GlueJobOperator(
    task_id="clean_orders",
    job_name="clean-orders",
    script_args={"--run_date": "{{ ds }}"},
    aws_conn_id="aws_default",
)
```

Define this operator inside a DAG.

## Common Pitfalls

- Calling hooks while the DAG file loads
- Passing credentials through templates or logs
- Installing provider versions without compatibility checks
- Moving large data through an Airflow worker unnecessarily

## Interview Questions

**1. Operator or hook?**

An operator defines a task. A hook provides system access for task code.

**2. Where should credentials live?**

In a managed secret backend with least privilege.

**3. Why use a deferrable operator?**

To release worker capacity during long external waits.

## Interview Answers in Depth

**Operator versus hook?**

**Strong answer:** An operator is a task template with a defined purpose. A hook is the client that handles connection and protocol. Operators use hooks. I use existing operators for standard jobs and hooks in Python tasks for custom logic.

**A worker died while a Spark job ran. What happens on retry?**

**Strong answer:** Without protection a second job starts while the first one continues, and both may write. I use a deterministic job ID, check for an existing one, attach or cancel it, and make the write atomic and idempotent.

**Trap:** assuming that the external job dies with the worker.

**How do you handle credentials in Airflow?**

**Strong answer:** Prefer workload identity, otherwise a secret backend, with least privilege, separate per environment and rotated. Nothing in code, Variables in clear text or logs. I consider that DAG authors may access shared connections, so I separate teams by environment or identity when needed.

## Links

- Secrets Management
- Connecting to Databases
