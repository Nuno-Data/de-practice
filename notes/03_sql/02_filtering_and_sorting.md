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

## Deep Dive

**A filter is a promise about which rows matter**

Most performance in data systems comes from not reading data. A filter is how you tell the engine what it may ignore. But the engine can only use that information if the filter matches the way data is stored: an index, a partition, a sort order or block statistics. The same logical condition can read one page or the whole table depending on how you write it.

**What sargable really means**

An index is sorted by the stored value. If you ask for ordered_at between two values, the engine can jump to the start and stop at the end. If you ask for YEAR(ordered_at) = 2026, the index is not sorted by that function, so the engine may have to compute it for every row. The fix is to move the calculation to the constant: ordered_at >= '2026-01-01' AND ordered_at < '2027-01-01'. The same idea applies to casting a column, adding to it, or comparing text with a number. Some databases have expression indexes or can simplify certain functions, but writing the range keeps you independent of that.

**Why half-open ranges are the professional default**

BETWEEN includes both ends. For dates that is fine. For timestamps, BETWEEN '2026-01-01' AND '2026-01-31' stops at midnight at the start of January 31 and loses almost the whole last day. Writing 23:59:59 still loses the final fraction of a second, and it depends on precision. A half-open range has none of these problems, and consecutive ranges join perfectly, which is exactly what incremental pipelines need.

**Leading wildcards and text search**

LIKE 'Por%' can use an ordered index, because it describes a range. LIKE '%por%' cannot, because the match may be anywhere. For real search you need a different structure, such as a trigram or full-text index. Case also matters: collation decides whether 'porto' equals 'Porto', and it differs between systems, so make it explicit when it affects results.

**AND, OR and the optimizer**

AND binds tighter than OR. Missing parentheses is one of the most common logic errors in reports. OR across different columns is also harder to optimize, because one index rarely covers both sides. A UNION of two simpler queries can be faster, but be careful to remove rows that satisfy both.

**Selectivity: why the engine ignores your index**

If a condition keeps 60 percent of the rows, using an index means jumping back and forth for most of the table, which is slower than reading it straight through. Choosing a scan is then correct. An index helps when the filter is selective, or when it contains all the needed columns.

**Sorting costs more than people expect**

Sorting n rows takes roughly n times log n comparisons, and it must usually see all rows before it can return the first. If the data does not fit in memory, it spills to disk. In a distributed engine a global sort also moves data between nodes. Three ideas reduce this: filter first, sort only the columns you need, and use an existing order. With a LIMIT, the engine can keep only the best few rows instead of sorting everything.

**Why OFFSET pagination gets slower**

OFFSET 100000 LIMIT 20 must produce and discard 100,000 rows. Every page is slower than the last, and rows inserted meanwhile cause duplicates and gaps. Keyset pagination remembers the last sort key and continues after it, so each page costs about the same. It requires a unique, ordered key and cannot jump to an arbitrary page.

**The month-end bug**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES (1, TIMESTAMP '2026-01-31 00:00:00'), (2, TIMESTAMP '2026-01-31 18:00:00'), (3, TIMESTAMP '2026-02-01 00:00:00')) AS t(id, ordered_at);

SELECT COUNT(*) FROM orders WHERE ordered_at BETWEEN '2026-01-01' AND '2026-01-31';

SELECT COUNT(*) FROM orders WHERE ordered_at >= '2026-01-01' AND ordered_at < '2026-02-01';
```

**Result:** 1, then 2. The first query loses the evening order.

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

## Interview Answers in Depth

**My query has an index on the date but still scans the table. Why?**

**Strong answer:** Several causes are common. The column may be wrapped in a function or converted to another type. The filter may keep so many rows that a scan is cheaper. Statistics may be stale. Or the date may not be the leading column of a composite index. I check the plan, compare estimated and actual rows, rewrite the condition as a range on the bare column, and refresh statistics if needed.

**Trap:** forcing the index before understanding why it was not chosen.

**How would you paginate a very large table?**

**Strong answer:** Keyset pagination: order by a stable unique key, such as created_at and id, and request rows after the last pair. It stays fast and does not skip or repeat rows when data is inserted. OFFSET is acceptable for small results or when users must jump to a page number.

**Follow-up: what if the sort column is not unique?** Add the primary key as a tie-breaker.

**Why do you use greater-or-equal and less-than instead of BETWEEN?**

**Strong answer:** Because BETWEEN includes the end, which is wrong for timestamp ranges, and half-open ranges join without gaps or overlaps. That makes daily and monthly loads safe.

## Links

- NULL Handling
- Query Plans and Optimization
