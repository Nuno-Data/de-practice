# ACID and Transactions

## Summary

A transaction groups operations into one unit. **ACID** describes guarantees that keep the unit reliable.

## Key Concepts

| Property | Meaning |
|---|---|
| Atomicity | All changes happen or none do |
| Consistency | Defined rules remain valid |
| Isolation | Concurrent work does not interfere beyond the chosen level |
| Durability | Committed changes survive the failures covered by the system |

- A **savepoint** allows part of a transaction to be rolled back
- Keep transactions short
- ACID consistency is different from consistency in CAP

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Relational transactions | RDS, Aurora | Cloud SQL, AlloyDB |
| Distributed SQL transactions | Aurora DSQL | Spanner |
| NoSQL transactions | DynamoDB transactions | Firestore transactions |
| Warehouse transactions | Redshift | BigQuery multi-statement transactions |

## Examples

**Roll back a failed transfer**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER CHECK (balance >= 0))")
db.executemany("INSERT INTO accounts VALUES (?, ?)", [(1, 100), (2, 50)])
db.commit()

try:
    with db:
        db.execute("UPDATE accounts SET balance = balance + 200 WHERE id = 2")
        db.execute("UPDATE accounts SET balance = balance - 200 WHERE id = 1")
except sqlite3.IntegrityError:
    print("rolled back")
print(db.execute("SELECT balance FROM accounts ORDER BY id").fetchall())
```

**Output:** rolled back, then [(100,), (50,)]

**Use a savepoint**

```sql
CREATE TABLE items (id INTEGER);
BEGIN;
INSERT INTO items VALUES (1);
SAVEPOINT before_second;
INSERT INTO items VALUES (2);
ROLLBACK TO before_second;
INSERT INTO items VALUES (3);
COMMIT;
SELECT id FROM items ORDER BY id;
```

**Result:** 1, 3

**Transactional outbox**

```sql
CREATE TABLE orders (id INTEGER PRIMARY KEY, total REAL);
CREATE TABLE outbox (event_id TEXT PRIMARY KEY, body TEXT, published INTEGER DEFAULT 0);
BEGIN;
INSERT INTO orders VALUES (10, 50);
INSERT INTO outbox (event_id, body) VALUES ('e1', '{"order_id":10}');
COMMIT;
SELECT event_id, body FROM outbox WHERE published = 0;
```

**Result:** e1 is ready to publish. Consumers still need to handle duplicate delivery.

## Common Pitfalls

- Calling an external service while holding a transaction open
- Assuming a database transaction also covers a message queue
- Retrying an uncertain commit without idempotency
- Forgetting to handle rollback errors

## Interview Questions

**1. Explain ACID.**

Atomicity, consistency, isolation and durability.

**2. Why use an outbox?**

To save a business change and its event intent in one transaction.

**3. What is a savepoint?**

A point inside a transaction to which work can be rolled back.

## Links

- Isolation Levels and Locking
- Idempotency and Reprocessing
