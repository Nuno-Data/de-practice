# Linux File System and Navigation: Python: the same search in code

from pathlib import PurePosixPath

paths = ["lake/raw/2026-12-01/orders.csv", "lake/raw/2026-12-01/_SUCCESS", "lake/curated/orders.parquet"]
print([p for p in paths if PurePosixPath(p).match("lake/raw/*/*.csv")])

# Output: ['lake/raw/2026-12-01/orders.csv']
