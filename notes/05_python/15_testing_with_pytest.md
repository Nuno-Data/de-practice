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

## Links

- Unit and Integration Testing for Pipelines
- Testing and Linting in CI
