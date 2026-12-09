# Pull Requests and Code Review: Python: is this pull request too large

files = {"models/fct_orders.sql": (120, 30), "models/schema.yml": (40, 5), "tests/test_orders.py": (80, 0), "seeds/countries.csv": (900, 0)}
code_lines = sum(a + d for f, (a, d) in files.items() if not f.startswith("seeds/"))
print(code_lines, "lines: ok to review" if code_lines <= 400 else "lines: split it")

# Output: 275 lines: ok to review. Generated or seed files are reviewed differently from logic.
