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

## Deep Dive

**Most DAG bugs are not in the DAG**

They are in the code it calls, in the data it assumes, and in the environment it runs in. So the test strategy is layered: logic outside Airflow by ordinary tests, structure by fast tests, integration in an environment like production, and data checks on every run.

**Level 1: does it import?**

Load all DAG files in CI with the same Airflow, provider and Python versions, and fail if there are import errors. It catches missing packages, syntax and cycles. Also measure import time and fail above a limit, since parsing speed is a shared resource.

**Level 2: is the structure right?**

Assert rules, not a copy of the code: every task has an owner, retries and timeout. Catchup is explicit. No DAG writes a table that another writes. The quality check is upstream of publish. Such policy tests protect a platform with many authors.

**Level 3: logic**

Extract functions and SQL into modules and test with small data. For SQL, run it on a real engine with fixtures. DuckDB is quick, and for dialect-specific features use the target engine.

**Level 4: run it**

Execute the DAG for one interval in a test environment with test data, then again for the same interval, and compare. Interrupt it in the middle, rerun and compare. These two tests find more real problems than anything else.

**Level 5: production checks**

Freshness, counts, uniqueness, reconciliation. They detect what no test before deployment can: that the world changed.

**Same artifact everywhere**

Build an image or bundle from a commit, test it, and promote that exact artifact. If production resolves dependencies at deployment, it may get other versions than those tested. Use constraints and locks.

**Deploying while runs are active**

A run may have executed its first half with the old code. Options: deploy in a quiet period, pause and wait, or write compatible changes. Renaming a task in the middle of a run confuses state. Airflow 3's versioned bundles help, and you should still make changes compatible.

**Schema changes with DAG changes**

Add the column first, deploy code that writes it, deploy readers, remove the old one later. Expand and contract, as with applications. Rollback of code must work with the new schema, or there is no rollback.

**Shadow runs**

For an important rewrite, run the new version in parallel with its output in another table, compare for a week, then switch. It costs double compute for a week, and is cheap against a wrong report.

**Rollback**

Know what rolling back means: code returns, but data written by the bad version remains. Have the list of affected intervals and the way to rebuild them. Write it in the release note before deploying.

**Environments and data**

Test data should be representative and not personal. Production credentials must not be reachable from development. A DAG in development that writes to production because of a wrong variable is a classic accident: make the write permission impossible, not only improbable.

**Change process**

Branch, review with the questions of a data reviewer, CI, deploy to test, validate, deploy paused or limited to production, watch the first runs, then announce. Record version in run metadata so that you can relate results to releases.

**A policy test for every DAG**

```python
dags = {
    "sales": {"catchup": False, "tasks": {
        "load": {"timeout": 60, "retries": 2, "up": []},
        "check": {"timeout": 10, "retries": 0, "up": ["load"]},
        "publish": {"timeout": 10, "retries": 1, "up": ["check"]}}},
}

def upstream(tasks, name):
    direct = set(tasks[name]["up"])
    return direct | {x for u in direct for x in upstream(tasks, u)}

def test_every_task_has_a_timeout():
    assert all(t["timeout"] for d in dags.values() for t in d["tasks"].values())

def test_publish_waits_for_the_check():
    assert all("check" in upstream(d["tasks"], "publish") for d in dags.values())

def test_catchup_is_explicit():
    assert all(isinstance(d.get("catchup"), bool) for d in dags.values())
```

**Result:** 3 passed. The same rules apply to every DAG that someone adds later.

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

## Interview Answers in Depth

**How do you test Airflow DAGs?**

**Strong answer:** Import and structure tests in CI with production versions, unit tests of logic outside Airflow, SQL tests on an engine, an integration run for one interval, then rerun and failure tests, and data checks in production. I keep DAGs thin so that most logic is testable without Airflow.

**Trap:** only checking that the file imports.

**How do you deploy a change without breaking running DAGs?**

**Strong answer:** Compatible changes, expand and contract for schemas, one tested artifact, deployment in a quiet time or with the DAG paused, monitoring of the first run, and a rollback plan that includes data.

**How do you validate a complete rewrite of a pipeline?**

**Strong answer:** Run both in parallel on the same inputs, compare counts, totals and row differences by key, explain each difference, include a rerun and a late-data case, and switch with the old version ready for a period.

**Follow-up: what if results differ?** Find out which one is right with the business. Sometimes the old one was wrong, and this must be communicated.

## Links

- Testing with pytest
- CI-CD for Data Pipelines and Schema Changes
