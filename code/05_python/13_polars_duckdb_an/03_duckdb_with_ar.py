# Polars, DuckDB and PyArrow: DuckDB with Arrow input

import duckdb
import pyarrow as pa

orders = pa.table({"city": ["Porto", "Porto", "Lisbon"], "total": [50, 30, 20]})
with duckdb.connect() as db:
    db.register("orders", orders)
    query = "SELECT city, SUM(total) AS revenue FROM orders GROUP BY city ORDER BY city"
    print(db.execute(query).fetchall())

# Output: [('Lisbon', 20), ('Porto', 80)]
