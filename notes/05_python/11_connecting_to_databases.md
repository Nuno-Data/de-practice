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

## Deep Dive

**A connection is an expensive, limited, stateful thing**

Opening one involves network, authentication and memory on the server: in PostgreSQL a process for each. It carries state: an open transaction, settings, temporary tables. A server may accept only a few hundred. So connections should be pooled, returned quickly, and returned clean.

**Pool arithmetic**

With 30 service instances and a pool of 20 each, you may open 600 connections to a database that allows 200. The sum of all pools matters, not your own. A larger pool is often slower, because the database has only so many cores: too many active queries compete. Small pools with a short queue usually perform better. Use a server-side pooler when there are many clients, and know that transaction pooling forbids session features such as some prepared statements and temporary tables.

**Parameters, always**

Parameters send values separately from SQL, so a quote in a name cannot change the statement. They also let the server reuse plans. They cannot replace table or column names, so choose those from an allowed list. String formatting of values is the classic vulnerability, and also the classic bug with apostrophes.

**Transactions and forgetting**

Many drivers begin a transaction at the first statement and leave it open until you commit. A script that reads and then works for two hours holds a transaction the whole time. In PostgreSQL this state, idle in transaction, prevents cleanup and can hold locks. Read, commit, then compute. Use context managers, and know exactly what yours does: commit, rollback, close, or return to the pool.

**Fetching**

fetchall brings everything into memory. fetchmany or iterating reads in batches, but with some drivers the client still buffers the complete result unless you use a server-side cursor. A server-side cursor keeps a transaction open, so for long exports prefer keyset ranges or a bulk export.

**Writing fast**

| Method | Relative speed |
|---|---|
| One insert and commit per row | Slowest |
| executemany in one transaction | Better |
| Multi-row insert | Good |
| COPY or bulk API | Best |

The difference can be a hundred times, mainly because of round trips and commits. For warehouses, upload files and load them.

**Retries and what is safe**

Deadlocks and serialization failures are normal under concurrency. The right response is to retry the whole transaction, not the last statement. A connection lost during commit leaves an unknown outcome: make the operation idempotent, with a unique key, so that repeating is safe.

**Timeouts**

Set connection, statement and lock timeouts. A statement that runs for ever holds a connection. An ALTER TABLE waiting for a lock blocks all queries that arrive after it, which can stop an application within seconds. A short lock timeout is a simple protection.

**ORM or SQL?**

An ORM is productive for application logic with objects. It can hide expensive patterns. The N plus 1 problem is the classic: load 100 orders, then one query per order for its customer, so 101 queries instead of one join. Log the SQL in development and count queries per operation. For analytics and bulk work, write SQL.

**Least privilege**

A reporting job should have a read-only role. Migrations use a different role from the application. Credentials come from a secret manager or an identity service, rotate, and are never in code or logs. Require TLS with certificate verification.

**Testing**

SQLite is fine for learning and different from PostgreSQL in types, constraints, concurrency and dialect. Test database code against the same engine as production, for example in a container, with migrations applied and data rolled back after each test.

**N plus 1, counted**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("CREATE TABLE c(id, name); CREATE TABLE o(id, cid);")
db.executemany("INSERT INTO c VALUES (?, ?)", [(i, f"c{i}") for i in range(10)])
db.executemany("INSERT INTO o VALUES (?, ?)", [(i, i % 10) for i in range(100)])
queries = []
db.set_trace_callback(queries.append)
for oid, cid in db.execute("SELECT id, cid FROM o").fetchall():
    db.execute("SELECT name FROM c WHERE id = ?", (cid,)).fetchone()
first = len(queries)
db.execute("SELECT o.id, c.name FROM o JOIN c ON c.id = o.cid").fetchall()
print(first, len(queries) - first)
db.close()
```

**Output:** 101 queries against 1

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

## Interview Answers in Depth

**How does connection pooling work, and how do you size it?**

**Strong answer:** A pool keeps open connections and lends them, so we avoid setup and limit concurrency. I size the total across all instances below the server's limit, with reserve for administration, and start small, because throughput is bounded by database cores and I/O. I set a wait timeout and monitor waiting time.

**Trap:** increasing the pool when the database is already saturated.

**How do you load 10 million rows into PostgreSQL from Python?**

**Strong answer:** COPY from a stream into an unlogged or staging table, in chunks, validate, then upsert or swap in one transaction. I consider dropping and recreating indexes for an initial load. I avoid row-by-row inserts.

**Your job caused idle in transaction sessions. What happened?**

**Strong answer:** It started a transaction, maybe with a SELECT, and did other work without committing. I shorten the transaction, commit after reading, use context managers, and set an idle timeout on the server.

## Links

- Relational Databases
- ACID and Transactions
