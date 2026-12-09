# Query Engines: Trino, Athena, Spark: SQL: inspect a query plan

import duckdb, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = (Path(folder) / "data.parquet").as_posix()
    with duckdb.connect() as db:
        db.execute(f"COPY (SELECT range AS id, 'unused' AS notes FROM range(100)) TO '{path}' (FORMAT parquet)")
        plan = db.execute("EXPLAIN SELECT id FROM read_parquet(?) WHERE id > 90", [path]).fetchall()[0][1]
        print("id" in plan, "notes" not in plan)

# Output: True True
