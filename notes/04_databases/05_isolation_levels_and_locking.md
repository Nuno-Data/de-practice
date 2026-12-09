# Isolation Levels and Locking

## Summary

Isolation controls what concurrent transactions can **see and affect**. Stronger isolation prevents more anomalies but may require waiting or retrying.

## Key Concepts

| Standard level | Dirty read | Non-repeatable read | Phantom |
|---|---|---|---|
| Read uncommitted | Possible | Possible | Possible |
| Read committed | Prevented | Possible | Possible |
| Repeatable read | Prevented | Prevented | Possible |
| Serializable | Prevented | Prevented | Prevented |

Actual implementations can be stronger. For example, PostgreSQL Repeatable Read also prevents phantoms.

- **MVCC** keeps versions so readers and writers interfere less
- **Pessimistic locking** locks before a change
- **Optimistic locking** checks whether a version changed
- A **deadlock** is a cycle of transactions waiting for each other
- **Write skew** can break a rule across rows under snapshot isolation

## Deep Dive

**The question behind isolation**

If two transactions run together, is the result the same as if they ran one after the other? When yes, it is serializable. All weaker levels allow some results that no order could produce. The names in the standard describe which strange effects are allowed.

**The anomalies, as stories**

Dirty read: you read a price that another transaction later rolled back. Non-repeatable read: you read a balance twice and it differs. Phantom: you count bookings twice and a new one appears. Lost update: two people edit the same stock, both read 10, both subtract 1 and write 9. Write skew: two doctors are on call, each checks that another one remains, both leave. In the last one each transaction wrote a different row, so no row conflict exists, and still the rule is broken.

**The levels**

| Level | Still possible in the SQL standard |
|---|---|
| Read uncommitted | Dirty, non-repeatable, phantom |
| Read committed | Non-repeatable, phantom |
| Repeatable read | Phantom |
| Serializable | None |

Real databases differ from the standard. PostgreSQL's repeatable read is snapshot isolation, which prevents phantoms but allows write skew. MySQL InnoDB uses next-key locks. Oracle's serializable is also snapshot isolation. Defaults differ: PostgreSQL, Oracle and SQL Server start at read committed, MySQL at repeatable read. Saying that the same name means different things is a strong answer.

**Snapshot isolation in one paragraph**

Each transaction sees the database as of its start. Readers and writers do not block each other. If two transactions change the same row, the second fails or waits. It is ideal for reports: one consistent moment without blocking. Its gap is write skew.

**Preventing lost updates**

1. One atomic statement: SET stock = stock - 1 WHERE stock > 0
1. SELECT FOR UPDATE, then change
1. Version column: update where version = 7, and check that one row changed
1. Serializable, with retry

The first is simplest and often overlooked. The third is right if a person edits a form for minutes, since you cannot hold a lock that long.

**Locks**

Shared locks allow others to read, exclusive ones do not. Row locks permit concurrency, table locks stop it. Range or predicate locks protect against new rows that would match. Some databases escalate many row locks to a table lock. Schema changes usually take strong locks: an ALTER that waits behind a long query also makes all later queries wait behind it. Set a lock timeout before any ALTER in production.

**Deadlocks**

T1 locks A and wants B, T2 locks B and wants A. The database detects it and cancels one. It is a normal event, not a disaster: retry the entire transaction. Reduce it by locking in a fixed order, short transactions and good indexes, because an update without an index can lock more than you think.

**Retry is part of the contract**

At serializable or repeatable read, the database may reject a transaction with a serialization failure. The application must repeat everything from the first read, since decisions were based on data that changed. Retrying only the last statement is wrong.

**Advisory locks and queues**

SELECT ... FOR UPDATE SKIP LOCKED lets several workers take different rows from a job table without waiting. An advisory lock lets the application define its own, for example one run per pipeline. Both disappear with the connection or transaction, which is safer than a flag in a table that remains after a crash.

**Pipelines and isolation**

Extracting several related tables one after another at read committed sees different moments: an order without its customer. Use one snapshot transaction for all, or accept and reconcile. Long snapshots delay cleanup, so prefer a replica or an export.

**Lost update, and the version check**

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE s(id INT, stock INT, version INT)")
db.execute("INSERT INTO s VALUES (1, 10, 1)")
first = second = db.execute("SELECT stock, version FROM s").fetchone()

def save(read):
    cur = db.execute("UPDATE s SET stock = ?, version = version + 1 WHERE id = 1 AND version = ?", (read[0] - 1, read[1]))
    return cur.rowcount

print(save(first), save(second))
print(save(db.execute("SELECT stock, version FROM s").fetchone()), db.execute("SELECT stock FROM s").fetchone())
db.close()
```

**Output:** 1 0, so the second save is refused. After reading again: 1 (8,)

## AWS and GCP

| Service | What to check |
|---|---|
| AWS RDS and Aurora | Isolation rules of the selected engine |
| AWS DynamoDB | Conditional writes and transactions |
| GCP Cloud SQL and AlloyDB | Isolation rules of the selected engine |
| AWS Aurora DSQL | Fixed Repeatable Read isolation |
| GCP Spanner | Serializable by default, with Repeatable Read available |

## Examples

**Optimistic locking with a version**

```sql
CREATE TABLE products (id INTEGER PRIMARY KEY, stock INTEGER, version INTEGER);
INSERT INTO products VALUES (1, 10, 1);
UPDATE products SET stock = 9, version = 2 WHERE id = 1 AND version = 1;
UPDATE products SET stock = 8, version = 2 WHERE id = 1 AND version = 1;
SELECT stock, version FROM products;
```

**Result:** 9, 2. The second stale update changes nothing.

**Avoid a lost update with one conditional statement**

```sql
UPDATE products SET stock = stock - 1 WHERE id = 1 AND stock >= 1 RETURNING stock;
```

**Result:** 8

**Lock a row (PostgreSQL)**

```text
BEGIN;
SELECT stock FROM products WHERE id = 1 FOR UPDATE;
UPDATE products SET stock = stock - 1 WHERE id = 1;
COMMIT;
```

**Workers claim different jobs (PostgreSQL)**

```text
WITH next_job AS (
    SELECT id FROM jobs
    WHERE status = 'ready'
    ORDER BY id
    FOR UPDATE SKIP LOCKED
    LIMIT 1
)
UPDATE jobs
SET status = 'running'
WHERE id IN (SELECT id FROM next_job)
RETURNING id;
```

**Python: avoid deadlock with consistent lock order**

```python
from threading import Lock

locks = {1: Lock(), 2: Lock()}
def transfer(source, target):
    first, second = sorted([source, target])
    with locks[first]:
        with locks[second]:
            return f"{source} to {target}"
print(transfer(2, 1))
```

**Output:** 2 to 1

## Common Pitfalls

- Assuming an isolation name behaves identically everywhere
- Reading a value, calculating, and writing without protection
- Holding locks during user interaction
- Not retrying serialization failures

## Interview Questions

**1. What is a phantom read?**

Rerunning a range query sees rows added or removed by another transaction.

**2. Optimistic or pessimistic locking?**

Optimistic suits rare conflicts. Pessimistic suits frequent conflicts or costly retries.

**3. How do you reduce deadlocks?**

Keep transactions short, lock in a consistent order, and retry the victim safely.

## Interview Answers in Depth

**Explain the isolation levels.**

**Strong answer:** Read uncommitted may show uncommitted data. Read committed shows only committed data, but two reads can differ. Repeatable read keeps what I read stable, and the treatment of phantoms depends on the database. Serializable behaves like some serial order. I add that implementations differ, and that snapshot isolation allows write skew.

**Trap:** reciting the table as if all databases follow it.

**Two users book the last seat at the same time. How do you prevent a double booking?**

**Strong answer:** A unique constraint on event and seat is the strongest guarantee: one insert fails. Or an atomic conditional update that checks that it is free. I handle the failure with a clear message. If payment is involved, I hold the seat with an expiry and use an idempotency key.

**Follow-up: why not check with SELECT first?** Both can see the seat as free before either writes.

**What is a deadlock, and how do you handle it?**

**Strong answer:** A cycle of transactions waiting for each other. The database cancels one. I retry that transaction with backoff, and reduce occurrences with a fixed lock order, short transactions and indexes. I log them, because an increase shows a design problem.

## Links

- ACID and Transactions
- CAP Theorem and Consistency Models
