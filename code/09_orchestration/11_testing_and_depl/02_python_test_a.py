# Testing and Deploying DAGs: Python: test a pure rule

def target_path(day):
    return f"sales/order_date={day}/data.parquet"

assert target_path("2026-01-01") == "sales/order_date=2026-01-01/data.parquet"
print("passed")

# Output: passed
