# Athena and Lake Formation: SQL: create a columnar result in DuckDB

import duckdb, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = (Path(folder) / "result.parquet").as_posix()
    with duckdb.connect() as db:
        db.execute(f"COPY (SELECT range AS id, range % 2 AS city FROM range(100)) TO '{path}' (FORMAT parquet)")
        print(db.execute("SELECT COUNT(*) FROM read_parquet(?) WHERE city = 1", [path]).fetchone()[0])

# Output: 50
