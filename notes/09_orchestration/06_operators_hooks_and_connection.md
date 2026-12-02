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

## Links

- Secrets Management
- Connecting to Databases
