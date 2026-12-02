"""Build lab.duckdb: a small, repeatable retail database to practice with.

Run it again at any time to reset everything. The raw data has deliberate problems:
duplicate orders, messy city names, missing customers, late arrivals and a bad total.
"""
from pathlib import Path

import duckdb

DATABASE = Path(__file__).with_name("lab.duckdb")

STATEMENTS = [
    "CREATE SCHEMA raw",
    "CREATE SCHEMA staging",
    "CREATE SCHEMA marts",
    "CREATE SCHEMA sandbox",
    """CREATE TABLE raw.customers AS
       SELECT i AS customer_id, 'Customer ' || i AS name,
              CASE i % 4 WHEN 0 THEN ' Porto ' WHEN 1 THEN 'lisbon' WHEN 2 THEN 'FARO' ELSE 'Braga' END AS city,
              DATE '2025-01-01' + CAST(i % 300 AS INTEGER) AS signup_date
       FROM range(1, 501) AS t(i)""",
    """CREATE TABLE raw.products AS
       SELECT i AS product_id, 'Product ' || i AS name,
              CASE i % 3 WHEN 0 THEN 'Books' WHEN 1 THEN 'Office' ELSE 'Games' END AS category,
              CAST(5 + i % 40 AS DECIMAL(10, 2)) AS price
       FROM range(1, 101) AS t(i)""",
    """CREATE TABLE raw.orders AS
       SELECT i AS order_id, CASE WHEN i % 997 = 0 THEN 9999 ELSE 1 + (i * 7) % 500 END AS customer_id,
              TIMESTAMP '2026-01-01' + INTERVAL (i * 37) MINUTE AS ordered_at,
              CASE WHEN i % 20 = 0 THEN 'cancelled' WHEN i % 15 = 0 THEN 'new' ELSE 'paid' END AS status,
              TIMESTAMP '2026-01-01' + INTERVAL (i * 37 + CASE WHEN i % 50 = 0 THEN 4320 ELSE 5 END) MINUTE AS loaded_at
       FROM range(1, 5001) AS t(i)""",
    "INSERT INTO raw.orders SELECT * FROM raw.orders WHERE order_id % 250 = 0",
    """CREATE TABLE raw.order_items AS
       SELECT o AS order_id, n AS line_number, 1 + (o * 3 + n) % 100 AS product_id,
              1 + (o + n) % 4 AS quantity,
              CASE WHEN o = 1234 AND n = 1 THEN -10 ELSE CAST(5 + (1 + (o * 3 + n) % 100) % 40 AS DECIMAL(10, 2)) END AS unit_price
       FROM range(1, 5001) AS a(o), range(1, 4) AS b(n) WHERE n <= 1 + o % 3""",
]


def build(path=DATABASE):
    with duckdb.connect(str(path)) as db:
        for schema in ["sandbox", "marts", "staging", "raw"]:
            db.execute(f"DROP SCHEMA IF EXISTS {schema} CASCADE")
        for statement in STATEMENTS:
            db.execute(statement)
        return dict(db.execute("SELECT table_name, estimated_size FROM duckdb_tables() WHERE schema_name = 'raw' ORDER BY 1").fetchall())


if __name__ == "__main__":
    print(build())
