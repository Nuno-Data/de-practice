# Cloud SQL, AlloyDB and Spanner

## Summary

Choose Cloud SQL for common managed relational workloads, AlloyDB for demanding PostgreSQL-compatible workloads, and Spanner when **scale and distributed transactional needs** justify its model.

## Key Concepts

| Service | Starting fit |
|---|---|
| Cloud SQL | MySQL, PostgreSQL or SQL Server |
| AlloyDB | Higher-performance PostgreSQL-compatible use |
| Spanner | Distributed relational scale and consistency |

- Connection limits still matter in managed databases
- Spanner key design can create or avoid hot spots
- Test migration compatibility rather than relying on a label

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed relational | RDS | Cloud SQL |
| High-performance PostgreSQL | Aurora PostgreSQL | AlloyDB |
| Distributed SQL | Aurora DSQL | Spanner |

## Examples

**SQL: transaction rule in DuckDB**

```sql
CREATE TABLE inventory (product_id INTEGER, stock INTEGER CHECK (stock >= 0));
INSERT INTO inventory VALUES (1, 10);
BEGIN;
UPDATE inventory SET stock = stock - 3 WHERE product_id = 1 AND stock >= 3;
COMMIT;
SELECT stock FROM inventory;
```

**Result:** 7

**Python: size a connection pool**

```python
database_limit, reserved, instances = 200, 40, 8
print((database_limit - reserved) // instances)
```

**Output:** 20 connections per application instance

**Python: avoid an increasing hot key**

```python
import zlib

keys = [f"order-{number}" for number in range(1000)]
buckets = {zlib.crc32(key.encode()) % 8 for key in keys}
print(len(buckets))
```

**Output:** 8

**Python: choose a starting database**

```python
def choose(postgres, distributed):
    return "Spanner" if distributed else "AlloyDB or Cloud SQL" if postgres else "Cloud SQL"

print(choose(True, False), "|", choose(True, True))
```

**Output:** AlloyDB or Cloud SQL | Spanner, as a starting discussion

## Common Pitfalls

- Choosing Spanner before its access needs are known
- Opening a connection per request
- Assuming compatibility means identical behavior

## Interview Questions

**1. Cloud SQL or AlloyDB?**

Cloud SQL covers common managed engines. AlloyDB targets stronger PostgreSQL performance and features.

**2. When use Spanner?**

When distributed scale, availability and transactions justify it.

**3. How do you protect a database from many workers?**

Use pools, limits, short transactions and queues.

## Links

- Choosing a Database
- Isolation Levels and Locking
