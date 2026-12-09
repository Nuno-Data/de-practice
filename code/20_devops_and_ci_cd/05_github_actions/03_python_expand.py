# GitHub Actions: Python: expand a matrix

from itertools import product

matrix = {"python": ["3.12", "3.13"], "db": ["duckdb", "postgres"]}
jobs = [dict(zip(matrix, combo)) for combo in product(*matrix.values())]
print(len(jobs), jobs[0])

# Output: 4 {'python': '3.12', 'db': 'duckdb'}
