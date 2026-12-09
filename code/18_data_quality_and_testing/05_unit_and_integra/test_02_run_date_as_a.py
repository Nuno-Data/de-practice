# Unit and Integration Testing for Pipelines: Run date as a parameter

from datetime import date

def partition_path(run_date: date) -> str:
    return f"orders/year={run_date:%Y}/month={run_date:%m}/day={run_date:%d}"

def test_partition_path():
    assert partition_path(date(2026, 1, 5)) == "orders/year=2026/month=01/day=05"

# Result: 1 passed
