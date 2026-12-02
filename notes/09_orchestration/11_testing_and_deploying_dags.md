# Testing and Deploying DAGs

## Summary

Test **business logic, DAG imports, structure, integrations and rerun behavior**. Deploy a reviewed version with compatible providers and a rollback plan.

## Key Concepts

| Test | Protects |
|---|---|
| Unit | Business rules |
| DAG import | Syntax, imports and missing packages |
| DAG structure | Required tasks and settings |
| Integration | External behavior |
| End to end | Complete result |
| Rerun | Idempotency |

- Use an environment matching the target Airflow and provider versions
- Separate development, test and production access

## AWS and GCP

| Step | AWS | GCP |
|---|---|---|
| CI | CodeBuild or GitHub Actions | Cloud Build or GitHub Actions |
| DAG location | MWAA S3 bucket | Managed Airflow environment bucket |
| Deployment identity | IAM role | Workload Identity Federation and service account |

## Examples

**Python: test a pure rule**

```python
def target_path(day):
    return f"sales/order_date={day}/data.parquet"

assert target_path("2026-01-01") == "sales/order_date=2026-01-01/data.parquet"
print("passed")
```

**Output:** passed

**Python: check a DAG definition policy**

```python
definitions = [
    {"dag_id": "sales", "owner": "data", "catchup": False, "retries": 2},
    {"dag_id": "bad", "owner": "", "catchup": None, "retries": 0},
]

def errors(item):
    return [name for name, valid in {
        "owner": bool(item["owner"]),
        "catchup": isinstance(item["catchup"], bool),
        "retries": item["retries"] >= 1,
    }.items() if not valid]

print({item["dag_id"]: errors(item) for item in definitions})
```

**Output:** {'sales': [], 'bad': ['owner', 'catchup', 'retries']}

**Pytest: rerun safely**

```python
def load(target, rows):
    target.update({row["id"]: row for row in rows})

def test_rerun():
    target, rows = {}, [{"id": 1, "total": 20}]
    load(target, rows)
    load(target, rows)
    assert target == {1: {"id": 1, "total": 20}}
```

**Result:** 1 passed

**Test DAG imports in the target environment**

```text
from airflow.dag_processing.dagbag import DagBag

def test_dags_import():
    bag = DagBag(dag_folder="dags", include_examples=False)
    assert bag.import_errors == {}
    assert "daily_sales" in bag.dags
```

This import location depends on the Airflow version. Check the version you deploy.

**Test with the CLI**

```text
airflow dags list-import-errors
airflow dags test daily_sales 2026-01-01
airflow tasks test daily_sales extract 2026-01-01
```

**GitHub Actions outline**

```text
name: dags
on: [pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt -c constraints.txt
      - run: pytest
```

## Common Pitfalls

- Testing only that a DAG imports
- Deploying providers that differ from CI
- Testing against production data
- Having no rollback or paused rollout

## Interview Questions

**1. How do you test a DAG?**

Test rules, imports, structure, real integrations, quality and reruns.

**2. Why use constraints?**

To install a compatible, reproducible dependency set.

**3. How do you deploy safely?**

Review, test matching versions, deploy incrementally, monitor and keep a rollback.

## Links

- Testing with pytest
- CI-CD for Data Pipelines and Schema Changes
