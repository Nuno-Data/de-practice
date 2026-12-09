# Polars, DuckDB and PyArrow: DuckDB QUALIFY

import duckdb

with duckdb.connect() as db:
    db.execute("CREATE TABLE sales (city VARCHAR, amount INTEGER)")
    db.execute("INSERT INTO sales VALUES ('Porto', 10), ('Porto', 30), ('Lisbon', 20)")
    query = "SELECT * FROM sales QUALIFY ROW_NUMBER() OVER (PARTITION BY city ORDER BY amount DESC) = 1 ORDER BY city"
    print(db.execute(query).fetchall())

# Output: Lisbon 20, Porto 30
