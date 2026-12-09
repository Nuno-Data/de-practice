# Continuous Integration: Test selection by changed files

changed = {"src/etl/orders.py", "docs/readme.md"}
tests_for = {"src/etl/orders.py": ["tests/test_orders.py"], "src/etl/stock.py": ["tests/test_stock.py"]}
selected = sorted({t for f in changed for t in tests_for.get(f, [])})
print(selected if not any(f.endswith(("requirements.txt", "uv.lock")) for f in changed) else "all tests")

# Output: ['tests/test_orders.py']. A dependency change would run everything.
