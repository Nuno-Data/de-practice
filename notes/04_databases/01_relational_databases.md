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

## Links

- Normalization: 1NF to BCNF
- ACID and Transactions
