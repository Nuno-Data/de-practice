# Query Engines: Trino, Athena, Spark: SQL: DuckDB over generated files

import duckdb, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = (Path(folder) / "sales.parquet").as_posix()
    with duckdb.connect() as db:
        db.execute(f"COPY (SELECT range AS id, range % 10 AS city, range * 2 AS amount FROM range(1000)) TO '{path}' (FORMAT parquet)")
        print(db.execute("SELECT COUNT(*), SUM(amount) FROM read_parquet(?) WHERE city = 3", [path]).fetchone())

# Output: (100, 99600)
