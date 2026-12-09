# Relational Databases

## Summary

Relational databases store data in **tables** connected by keys. They combine SQL, constraints and transactions, which makes them a strong default for operational data.

## Key Concepts

| Component | Purpose |
|---|---|
| Table | Stores rows of one kind |
| Constraint | Protects valid data |
| Index | Speeds up selected reads |
| Transaction | Groups changes safely |
| Optimizer | Chooses an execution plan |
| Write-ahead log | Supports recovery and replication |

- A **connection pool** reuses connections
- A **view** stores a query, while a materialized view stores its result

## Deep Dive

**The idea that lasted fifty years**

Before relational databases, a program had to know the physical path to its data: which file, which pointer, which order. The relational model separated the question from the path. You describe the rows you want, and the database chooses how to find them. That is why you can add an index and the same query becomes fast without changing a line of code. This separation, called data independence, is the main reason why SQL survived every wave of replacement.

**Tables, keys and relationships**

A table is a set of facts of one kind. Each row should be one fact, identified by a key. A foreign key says that a fact refers to another fact that exists. Constraints are not decoration. They are the only rules that hold for every application, script, migration and human who writes to the database. Application checks protect one path. Constraints protect all of them.

**What happens to a query**

1. Parse: check syntax, resolve names and permissions
1. Rewrite: expand views, simplify
1. Plan: list possible ways, estimate rows and cost, choose one
1. Execute: run the operators and return rows

The optimizer's estimates come from statistics: number of rows, distinct values, common values, histograms. If statistics are old, or columns are correlated, estimates can be wrong by a factor of a thousand. Then it may choose a nested loop for a million rows. When a query suddenly becomes slow without any change in code, compare estimated and actual rows first.

**What happens to a write**

The database writes a description of the change to a log, the write-ahead log, and confirms when that log is safely stored. The table pages are changed in memory and written to disk later. After a crash it replays the log. Sequential log writing is fast, and one log record makes a change durable. The same log feeds replicas, change data capture and point-in-time recovery. If you understand the log, you understand half of database engineering.

**MVCC: readers and writers without waiting**

Many databases keep several versions of a row. A reader sees the version that was valid for its snapshot, while a writer creates a new one. So reading does not block writing. The price is old versions that must be removed. In PostgreSQL an update creates a new row version and leaves a dead one, and vacuum cleans up. A transaction that stays open for hours prevents cleanup, tables grow, and everything slows down.

**Normalization as a write guarantee**

If a customer's city is stored in each order, an update must change many rows, and one will be missed. Third normal form stores each fact once, so it cannot contradict itself. Analytics accepts controlled repetition because it reads far more than it writes and is rebuilt from a source. Normalized for writing, denormalized for reading is a good summary.

**Pages, memory and the buffer cache**

Data is stored in pages, 8 KB in PostgreSQL. To read one row, the whole page is read. If the pages you need are in memory, a query takes microseconds. If not, it takes a disk read each. A lookup for 10,000 scattered rows may read 10,000 pages, while a full scan of a small table reads fewer. That is why the optimizer sometimes ignores your index, and is right.

**Common failures in production**

| Symptom | Frequent cause |
|---|---|
| Slow after growth | Missing index, or plan changed |
| Everything waits | A long transaction or lock |
| Disk grows without data | Dead versions, unread log slot |
| Connections refused | No pooling, leaked connections |
| Lost update | Read, change, write without protection |

Most are caused by how the database is used rather than by the database.

**Vertical first**

One modern server can have terabytes of memory and serve tens of thousands of transactions per second. Most companies never outgrow it. Scale up, index, archive, cache and add read replicas before splitting the data. Distribution has a permanent cost in complexity.

**A constraint protects every path**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript("""
CREATE TABLE customer(id INTEGER PRIMARY KEY);
CREATE TABLE orders(id INTEGER PRIMARY KEY, cid INTEGER NOT NULL REFERENCES customer(id),
    total NUMERIC CHECK (total >= 0));
INSERT INTO customer VALUES (1);
""")
for row in [(1, 1, 20), (2, 99, 20), (3, 1, -5)]:
    try:
        db.execute("INSERT INTO orders VALUES (?, ?, ?)", row)
        print(row, "ok")
    except sqlite3.IntegrityError as error:
        print(row, error)
db.close()
```

**Output:** (1, 1, 20) ok, then FOREIGN KEY constraint failed, then CHECK constraint failed: total >= 0

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed PostgreSQL or MySQL | RDS, Aurora | Cloud SQL |
| High-performance PostgreSQL | Aurora PostgreSQL | AlloyDB |
| SQL Server | RDS for SQL Server | Cloud SQL for SQL Server |
| Distributed relational | Aurora DSQL | Spanner |

## Examples

**Constraints reject invalid data**

```sql
CREATE TABLE customers (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers (id),
    total NUMERIC NOT NULL CHECK (total >= 0)
);
INSERT INTO customers VALUES (1, 'ana@example.com');
INSERT INTO orders VALUES (10, 1, 50);
INSERT OR IGNORE INTO customers VALUES (2, 'ana@example.com');
SELECT COUNT(*) FROM customers;
```

**Result:** 1. INSERT OR IGNORE is SQLite syntax that skips the duplicate email.

**Use parameters from Python**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE customers (id INTEGER, email TEXT)")
db.execute("INSERT INTO customers VALUES (?, ?)", (1, "ana@example.com"))

unsafe_input = "x' OR '1'='1"
rows = db.execute("SELECT * FROM customers WHERE email = ?", (unsafe_input,)).fetchall()
print(rows)
```

**Output:** [] because the input is treated as a value, not as SQL.

## Common Pitfalls

- Building SQL by joining user input into strings
- Opening a new connection for every query
- Relying only on application checks
- Testing backups without testing a restore

## Interview Questions

**1. Why choose a relational database?**

For structured data, relationships, flexible queries and transactions.

**2. What does a connection pool do?**

It reuses a limited number of connections and reduces connection cost.

**3. How do parameters prevent SQL injection?**

They send values separately from the SQL structure.

## Interview Answers in Depth

**What happens when you run an UPDATE?**

**Strong answer:** The statement is parsed and planned, the rows are found and locked, and new values or versions are written to pages in memory. The change goes to the write-ahead log, and commit returns when the log is durable. Pages reach disk later at a checkpoint. After a crash, the log is replayed. Indexes are updated as needed, and old versions are cleaned later.

**Follow-up: why is a commit per row slow?** Each needs a durable log write. A single transaction for many rows shares it.

**A query that took 50 ms now takes 30 seconds. Where do you look?**

**Strong answer:** I compare the plan now and before, with estimated and actual rows. I check locks and waits, data growth, statistics, parameter values, and whether the cache is cold. I look at what changed: deployment, index, volume. I fix the cause, for example by analyzing the table or adding an index, and verify.

**Trap:** adding an index before looking at the plan.

**Why use foreign keys if the application already checks?**

**Strong answer:** Several writers exist, checks can race, and scripts bypass the application. The database enforces them in the transaction. I know the costs: checking on write, the need for an index on the referencing column, and ordering during loads. In warehouses they are often declared and not enforced, so there I test them.

## Links

- Normalization: 1NF to BCNF
- ACID and Transactions
