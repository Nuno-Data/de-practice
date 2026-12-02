# Connecting to Databases

## Summary

Database code should use **parameters, short transactions, connection management and bounded result sizes**.

## Key Concepts

| Component | Purpose |
|---|---|
| Driver | Communicates with a database |
| Connection | Session with the server |
| Cursor | Executes statements and reads results |
| Pool | Reuses a limited set of connections |
| ORM | Maps objects and tables |

- DB-API drivers share many ideas, but parameter styles differ
- Parameters protect values, not table or column names
- Use bulk loading for large datasets

## AWS and GCP

| Target | AWS | GCP |
|---|---|---|
| PostgreSQL | RDS, Aurora | Cloud SQL, AlloyDB |
| Warehouse | Redshift | BigQuery |
| Secrets | Secrets Manager | Secret Manager |
| Connection support | RDS Proxy | Cloud SQL connectors, managed pooling where available |

## Examples

**Use parameters and a transaction**

```python
import sqlite3
from contextlib import closing

with closing(sqlite3.connect(":memory:")) as db:
    db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, total REAL)")
    with db:
        db.executemany("INSERT INTO orders VALUES (?, ?)", [(1, 20), (2, 30)])
    print(db.execute("SELECT SUM(total) FROM orders WHERE id >= ?", (1,)).fetchone()[0])
```

**Output:** 50.0

**Read in batches**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE numbers (n INTEGER)")
db.executemany("INSERT INTO numbers VALUES (?)", [(n,) for n in range(5)])
cursor = db.execute("SELECT n FROM numbers ORDER BY n")
while rows := cursor.fetchmany(2):
    print([row[0] for row in rows])
db.close()
```

**Output:** [0, 1], [2, 3], [4]

**Return named columns**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
row = db.execute("SELECT 1 AS id, 'Porto' AS city").fetchone()
print(dict(row))
db.close()
```

**Output:** {'id': 1, 'city': 'Porto'}

**Allow only known column names**

```python
allowed = {"date": "order_date", "total": "total"}

def order_clause(choice):
    if choice not in allowed:
        raise ValueError("unsupported sort")
    return f"ORDER BY {allowed[choice]}"

print(order_clause("total"))
```

**Output:** ORDER BY total

**PostgreSQL with psycopg**

```text
import os
import psycopg

with psycopg.connect(os.environ["DATABASE_URL"]) as connection:
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, total FROM orders WHERE customer_id = %s", (7,))
        for row in cursor:
            print(row)
```

**BigQuery with parameters**

```text
from google.cloud import bigquery

client = bigquery.Client()
config = bigquery.QueryJobConfig(
    query_parameters=[bigquery.ScalarQueryParameter("city", "STRING", "Porto")],
    maximum_bytes_billed=100_000_000,
)
query = "SELECT order_id FROM `project.dataset.orders` WHERE city = @city"
for row in client.query(query, job_config=config):
    print(row.order_id)
```

## Common Pitfalls

- Formatting user values into SQL
- Fetching an unlimited result into memory
- Leaving transactions or connections open
- Assuming a SQLite connection context also closes it

## Interview Questions

**1. Why use a connection pool?**

To reuse connections and limit database load.

**2. How do you load millions of rows?**

Use the platform's bulk-load path, often through staged files.

**3. Can parameters replace column names?**

No. Validate identifiers against an allowlist.

## Links

- Relational Databases
- ACID and Transactions
