# Tools: Great Expectations, Soda, dbt Tests: Python: an expectation in plain Python

def expect_values_between(rows, col, low, high, mostly=1.0):
    ok = sum(low <= r[col] <= high for r in rows) / len(rows)
    return {"success": ok >= mostly, "observed": round(ok, 2)}

rows = [{"age": a} for a in (25, 40, 130, 33)]
print(expect_values_between(rows, "age", 0, 120), expect_values_between(rows, "age", 0, 120, mostly=0.7))

# Output: {'success': False, 'observed': 0.75} {'success': True, 'observed': 0.75}. The idea behind GX's mostly parameter.
