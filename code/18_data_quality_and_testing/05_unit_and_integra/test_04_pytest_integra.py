# Unit and Integration Testing for Pipelines: pytest: integration test with DuckDB

import duckdb

def load_daily(con):
    con.execute("CREATE OR REPLACE TABLE daily AS SELECT day, SUM(amount) AS total FROM orders GROUP BY day")

def test_load_daily():
    con = duckdb.connect()
    con.execute("CREATE TABLE orders AS SELECT * FROM (VALUES ('2026-12-01', 10), ('2026-12-01', 5), ('2026-12-02', 7)) AS t(day, amount)")
    load_daily(con)
    assert con.execute("SELECT * FROM daily ORDER BY day").fetchall() == [("2026-12-01", 15), ("2026-12-02", 7)]

# Result: 1 passed
