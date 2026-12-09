# Testing with pytest

## Summary

pytest tests Python behavior with plain assertions, fixtures and parameters. Data pipelines need tests for **logic, boundaries, data contracts and reruns**.

## Key Concepts

| Feature | Use |
|---|---|
| assert | Check a result |
| fixture | Prepare reusable state |
| parametrize | Run several cases |
| raises | Check an exception |
| monkeypatch | Replace a dependency |
| tmp_path | Use a temporary directory |

- Unit tests check small logic quickly
- Integration tests use real boundaries
- End-to-end tests check complete flows

## Deep Dive

**A test is a precise question**

Good tests ask what should happen, not how it happens. If a test breaks when you rename a private function, it is tied to the implementation. If it breaks when the behavior changes, it does its job. Tests also have a price: they must be read, run and maintained. Spend it where errors are likely or expensive.

**The pyramid for data work**

Many fast unit tests of pure transformations. Fewer integration tests with a real database, file format or API sandbox. A few end-to-end runs on a small realistic dataset. And beyond code, data tests that run in production on every load. Code tests cannot find a producer that changed the meaning of a field. Data tests cannot find a bug in a branch that today's data does not reach. You need both.

**What to test in a transformation**

Empty input, one row, nulls in each important column, duplicates, ties, boundary dates, unexpected categories, very large values, wrong types, unsorted input, and the rerun. A useful habit is to write one test for every production incident.

**Arrange, act, assert**

Small visible data, one action, a clear expectation. If a reader cannot see in the test why the expected value is 42, the test documents nothing. Avoid computing the expected value with the same logic as the code: it will repeat the same error.

**Fixtures**

They provide prepared resources and cleanup, with a scope: function, module or session. A session-scoped Spark or database saves time, but shared state must be isolated, for example by a transaction that is rolled back, or a schema per test. Tests that pass only in a certain order are sharing state.

**Parametrize**

One test body with many cases makes the specification visible as a table. Give ids so that failures are readable. Property-based testing goes further: you state a rule, such as deduplicating twice equals once, or allocated amounts always add up to the total, and the tool searches for counterexamples. It fits data code extremely well.

**Mocks: at the edges and few**

Mock what you do not own and cannot run: a payment service, the clock, randomness. If you mock your own modules, you test that the code calls itself. Patch the name where it is used, not where it is defined. Prefer a small fake class with real behavior over a mock with ten expectations. And verify the fake against the real service from time to time.

**Determinism**

Inject the clock and random seed, sort before comparing, use temporary directories, and avoid the network. A flaky test is worse than none, because people learn to ignore red. Quarantine it and fix it quickly.

**Testing idempotency and failure**

Run the load twice and compare. Raise an exception between two steps, then rerun. Deliver records in another order. Simulate a timeout after the server has done the work. These tests express the reliability that you claim in interviews.

**Comparing tables**

Compare schema, row count and values, ignoring order unless it matters, with tolerance for floats. On failure, show the differing rows. Keep golden files small and reviewed: updating a golden file without looking defeats it.

**Coverage**

It tells you what was not executed. It does not tell you that behavior was checked. 100 percent coverage with weak assertions is theater. Mutation testing, which changes your code to see whether tests fail, measures strength.

**In CI**

Run unit tests on every change within minutes, integration tests on merge, and larger ones nightly. Use the same Python, packages and engine versions as production. Make failures easy to reproduce locally.

**A property instead of examples**

```python
import random

def allocate(total, weights):
    base = [total * w // sum(weights) for w in weights]
    for i in range(total - sum(base)):
        base[i % len(base)] += 1
    return base

def test_allocation_always_adds_up():
    rng = random.Random(7)
    for _ in range(500):
        weights = [rng.randint(1, 9) for _ in range(rng.randint(1, 6))]
        total = rng.randint(0, 10_000)
        parts = allocate(total, weights)
        assert sum(parts) == total
        assert all(p >= 0 for p in parts)
```

**Result:** 1 passed, covering 500 generated cases

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Local substitute | moto or a compatible emulator | Available service emulators |
| Real integration test | Dedicated test account or resources | Dedicated test project |
| CI | CodeBuild or GitHub Actions | Cloud Build or GitHub Actions |

## Examples

**Test several cases**

```python
import pytest

def normalize(value):
    return value.strip().lower()

@pytest.mark.parametrize("raw, expected", [(" Porto ", "porto"), ("LISBON", "lisbon")])
def test_normalize(raw, expected):
    assert normalize(raw) == expected
```

**Result:** 2 passed

**Use a fixture and check an exception**

```python
import pytest

def total(rows):
    if not rows:
        raise ValueError("no rows")
    return sum(row["total"] for row in rows)

@pytest.fixture
def rows():
    return [{"total": 20}, {"total": 30}]

def test_total(rows):
    assert total(rows) == 50

def test_empty():
    with pytest.raises(ValueError, match="no rows"):
        total([])
```

**Result:** 2 passed

**Test idempotency with a database**

```python
import sqlite3

def load(db, rows):
    db.executemany(
        "INSERT INTO orders VALUES (?, ?) ON CONFLICT (id) DO UPDATE SET total = excluded.total",
        rows,
    )

def test_load_twice():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, total REAL)")
    load(db, [(1, 20)])
    load(db, [(1, 20)])
    assert db.execute("SELECT COUNT(*), SUM(total) FROM orders").fetchone() == (1, 20)
    db.close()
```

**Result:** 1 passed

**Use temporary files and approximate numbers**

```python
import json
import pytest

def test_file(tmp_path):
    path = tmp_path / "result.json"
    path.write_text(json.dumps({"rate": 0.1 + 0.2}), encoding="utf-8")
    assert json.loads(path.read_text(encoding="utf-8"))["rate"] == pytest.approx(0.3)
```

**Result:** 1 passed

**Replace a dependency**

```python
class Client:
    def fetch(self):
        raise RuntimeError("network")

def count(client):
    return len(client.fetch())

def test_count(monkeypatch):
    client = Client()
    monkeypatch.setattr(client, "fetch", lambda: [1, 2])
    assert count(client) == 2
```

**Result:** 1 passed

**Run tests**

```text
python -m pytest
python -m pytest -k idempotency -vv
```

## Common Pitfalls

- Testing only successful inputs
- Depending on test order
- Mocking everything and missing integration problems
- Using production data without approval

## Interview Questions

**1. What should you test in a pipeline?**

Transformations, schemas, boundaries, failures, reruns and important totals.

**2. Unit or integration test?**

A unit test isolates logic. An integration test checks real components together.

**3. What makes a good test?**

It is repeatable, focused, clear and fails for the right reason.

## Interview Answers in Depth

**How do you test a data pipeline?**

**Strong answer:** Unit tests for transformations with edge cases, integration tests with the real engine and formats, a small end-to-end run, rerun and failure tests, and data-quality checks in production with reconciliation. I separate logic from I/O to make this possible, and I add a test for each incident.

**Trap:** only describing unit tests.

**What do you mock?**

**Strong answer:** External systems I cannot run, the clock and randomness, through small interfaces. I prefer fakes with behavior. I do not mock the code under test or the database when its SQL is what I want to verify.

**A test fails one time in twenty. What do you do?**

**Strong answer:** I treat it as a bug: look for order, time, randomness, concurrency or shared state. I reproduce it with repeated runs and a fixed seed, isolate it, and temporarily quarantine it with an owner. Sometimes the flakiness is a real race in the product.

## Links

- Unit and Integration Testing for Pipelines
- Testing and Linting in CI
