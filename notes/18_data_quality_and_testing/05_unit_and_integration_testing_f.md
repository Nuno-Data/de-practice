# Unit and Integration Testing for Pipelines

## Summary

Pipeline code is software. **Unit tests check functions with small fixed data, integration tests check the pieces together with real engines**, and end-to-end tests run the whole flow on a small dataset.

## Key Concepts

| Level | Scope | Speed |
|---|---|---|
| Unit | One function or SQL model | Milliseconds |
| Integration | Pipeline with real database or files | Seconds to minutes |
| End-to-end | Source to dashboard on test data | Minutes |
| Contract | Agreement between producer and consumer | Fast |

- Keep transformations as pure functions: input in, output out
- Use small, readable fixtures with edge cases
- DuckDB or containers make local integration tests realistic

## Deep Dive

**Make code testable first**

Most pipeline code is hard to test because it mixes reading, transforming and writing in one function that connects to production. Separate them: an extract function, a pure transform that takes data and returns data, and a load function. The transform can then be tested with three rows in memory. This structure is called functional core, imperative shell. Saying it shows software engineering maturity.

**What a good unit test looks like**

Small input built in the test, so the reader sees it. One behavior per test, with a name that says it: test_late_events_go_to_next_day. Expected output written by hand, not by running the code. Edge cases: null, empty, duplicate, boundary values, time zones and daylight saving changes, unicode. Fast enough to run hundreds on every commit.

**Testing SQL**

SQL is code too. Options: dbt unit tests with given input rows and expected output, run against the real warehouse engine. DuckDB fixtures in pytest for portable SQL. SQLMesh tests. The important part is testing the logic with designed data, not only checking production results. Dialect differences matter: a test on DuckDB does not prove BigQuery behavior for every function.

**Integration tests**

They test the connections: does the code really read Parquet with this schema, does the MERGE work on this engine, does the connector handle pagination. Use real engines locally: DuckDB, PostgreSQL or Kafka in containers (Testcontainers starts them from the test). For cloud services use emulators where they exist, or a dedicated test project or account with small data. Mocks are fine for slow external APIs, but a mock that returns what you expect proves little.

**End-to-end tests**

Run the whole pipeline on a small, fixed dataset in an isolated environment, then compare outputs with expected results. Slower, so run on merge or nightly. They catch configuration errors, permissions and ordering problems that unit tests cannot.

**Testing properties, not examples**

Property-based testing (Hypothesis in Python) generates many inputs and checks rules that must always hold: output never has more rows than input for a filter, total is preserved by a reshape, running the job twice gives the same result. Good for finding edge cases you did not think of.

**Idempotency and re-runs**

Test that running a job twice for the same interval gives the same output, and that a failed run followed by a retry does not duplicate. This is the property that makes backfills safe. Many production incidents come from jobs that append on retry.

**Time in tests**

Never use the real clock in a transform. Pass the run date as a parameter. Then tests are repeatable, and backfills use the same code path. Freeze time in tests if a library reads it.

**Test data management**

Small hand-written fixtures for unit tests. Synthetic generated data for volume tests. Anonymized samples from production for realistic integration tests, never raw personal data in a repository. Keep fixtures next to the tests and review them like code.

**CI**

Linting and unit tests on every commit, integration tests on pull request, end-to-end on merge or nightly. Slim CI in dbt builds only changed models and their children. A pull request with a new model and no tests should fail review.

**A property that must always hold**

```python
import random

def dedupe(rows):
    return list({r["id"]: r for r in rows}.values())

random.seed(1)
ok = True
for _ in range(200):
    rows = [{"id": random.randint(1, 20)} for _ in range(random.randint(0, 30))]
    out = dedupe(rows)
    ok &= len(out) <= len(rows) and len(out) == len({r["id"] for r in rows}) and dedupe(out) == out
print(ok)
```

**Output:** True. Smaller or equal, one row per id, and applying it twice changes nothing.

**Run date as a parameter**

```python
from datetime import date

def partition_path(run_date: date) -> str:
    return f"orders/year={run_date:%Y}/month={run_date:%m}/day={run_date:%d}"

def test_partition_path():
    assert partition_path(date(2026, 1, 5)) == "orders/year=2026/month=01/day=05"
```

**Result:** 1 passed

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Local emulation | LocalStack (third party), moto | Pub/Sub and Bigtable emulators |
| Test environment | Separate account | Separate project |

## Examples

**pytest: edge cases with parametrize**

```python
import pytest

def clean_email(value):
    if value is None:
        return None
    value = value.strip().lower()
    return value if "@" in value else None

@pytest.mark.parametrize("raw, expected", [(" Ana@Example.com ", "ana@example.com"), ("bad", None), (None, None)])
def test_clean_email(raw, expected):
    assert clean_email(raw) == expected
```

**Result:** 3 passed

**pytest: integration test with DuckDB**

```python
import duckdb

def load_daily(con):
    con.execute("CREATE OR REPLACE TABLE daily AS SELECT day, SUM(amount) AS total FROM orders GROUP BY day")

def test_load_daily():
    con = duckdb.connect()
    con.execute("CREATE TABLE orders AS SELECT * FROM (VALUES ('2026-12-01', 10), ('2026-12-01', 5), ('2026-12-02', 7)) AS t(day, amount)")
    load_daily(con)
    assert con.execute("SELECT * FROM daily ORDER BY day").fetchall() == [("2026-12-01", 15), ("2026-12-02", 7)]
```

**Result:** 1 passed

**Python: idempotency test**

```python
target = {}

def load(rows):
    for r in rows:
        target[r["id"]] = r

batch = [{"id": 1, "v": "a"}, {"id": 2, "v": "b"}]
load(batch)
load(batch)
print(len(target))
```

**Output:** 2. Running twice gives the same result.

## Common Pitfalls

- Testing only the happy path
- Mocking the database so much that SQL is never run
- Huge copies of production data as fixtures
- Tests that depend on today's date

## Interview Questions

**1. How do you unit test SQL?**

Small input tables, run the model, compare with expected rows, for example with dbt unit tests or DuckDB.

**2. What does an integration test add?**

It shows that code, engine, schema and configuration work together.

**3. Which edge cases?**

Nulls, empty input, duplicates, late data, time zones, extreme values and schema changes.

## Interview Answers in Depth

**How do you test a PySpark or pandas transformation?**

**Strong answer:** I keep the transformation as a function from DataFrame to DataFrame, build a tiny input in the test, and compare with an expected DataFrame, ignoring row order. A local Spark session is shared across tests to keep them fast. Edge cases get their own tests.

**Follow-up: how do you test the read and write?** With an integration test on a temporary folder or container, separately.

**What would you mock and what not?**

**Strong answer:** I mock slow or paid external services. I do not mock the database engine that runs my SQL, because the SQL is what I want to test.

**Trap:** a mock returning the expected rows, so the test tests the mock.

**How do you know a pipeline is safe to rerun?**

**Strong answer:** A test runs it twice for the same interval and compares output, and the write uses overwrite of a partition or MERGE on a key.

## Links

- Testing with pytest
- Idempotency and Reprocessing
