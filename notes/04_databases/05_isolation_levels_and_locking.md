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

## Links

- ACID and Transactions
- CAP Theorem and Consistency Models
