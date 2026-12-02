# Filtering and Sorting

## Summary

**WHERE** selects rows and **ORDER BY** defines their sequence. Without ORDER BY, a SQL result has no guaranteed order.

## Key Concepts

| Operator | Use |
|---|---|
| = and <> | Match or differ |
| BETWEEN | Inclusive range |
| IN | Match a list |
| LIKE | Text pattern |
| IS NULL | Missing value |
| EXISTS | A related row exists |

- AND is evaluated before OR, so use parentheses
- Half-open time ranges include the start and exclude the end
- Add a unique tie-breaker to make sorting deterministic

## AWS and GCP

| Reduce data read | AWS | GCP |
|---|---|---|
| Warehouse | Redshift sort keys | BigQuery partitions and clusters |
| Lake | Athena partitions and Parquet | External-table partitions and Parquet |
| Operational | Aurora indexes, DynamoDB keys | Cloud SQL indexes, Firestore indexes |

## Examples

**Combine filters**

```sql
CREATE TABLE orders (order_id INTEGER, city TEXT, total REAL, ordered_at TEXT);
INSERT INTO orders VALUES
    (1, 'Porto', 50, '2026-01-01 10:00'), (2, 'Lisbon', 80, '2026-01-31 23:30'),
    (3, 'Porto', 80, '2026-02-01 00:00'), (4, NULL, 20, '2026-01-15 09:00');

SELECT order_id FROM orders
WHERE (city = 'Porto' OR city = 'Lisbon') AND total >= 60
ORDER BY order_id;
```

**Result:** 2, 3

**Filter a whole month safely**

```sql
SELECT order_id FROM orders
WHERE ordered_at >= '2026-01-01' AND ordered_at < '2026-02-01'
ORDER BY order_id;
```

**Result:** 1, 2, 4

**Sort with a tie-breaker and explicit null placement**

```sql
SELECT order_id, city, total FROM orders
ORDER BY CASE WHEN city IS NULL THEN 1 ELSE 0 END, total DESC, order_id;
```

**Result order:** 2, 3, 1, 4

**Search for a literal percent sign**

```sql
CREATE TABLE offers (label TEXT);
INSERT INTO offers VALUES ('10% off'), ('100 items');
SELECT label FROM offers WHERE label LIKE '%!%%' ESCAPE '!';
```

**Result:** 10% off

**Keyset pagination**

```sql
SELECT order_id, total FROM orders
WHERE total < 80 OR (total = 80 AND order_id > 2)
ORDER BY total DESC, order_id
LIMIT 2;
```

**Result:** orders 3 and 1, the rows after (80, 2)

## Common Pitfalls

- Comparing with NULL using =
- Using BETWEEN with a timestamp month end
- Mixing AND and OR without parentheses
- Wrapping an indexed column in a function unnecessarily

## Interview Questions

**1. Is BETWEEN inclusive?**

Yes, at both ends.

**2. How do you make pagination stable?**

Sort by a deterministic key and continue after the last key.

**3. What does sargable mean?**

A filter can use an index or pruning efficiently, often by leaving the column unwrapped.

## Links

- NULL Handling
- Query Plans and Optimization
