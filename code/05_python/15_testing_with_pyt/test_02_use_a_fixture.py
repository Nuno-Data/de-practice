# Testing with pytest: Use a fixture and check an exception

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

# Result: 2 passed
