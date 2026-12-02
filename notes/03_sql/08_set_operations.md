# Set Operations

## Summary

Set operations combine compatible query results **vertically**. Columns are matched by position, not by name.

## Key Concepts

| Operation | Result |
|---|---|
| UNION | Combined, duplicates removed |
| UNION ALL | Combined, duplicates kept |
| INTERSECT | Rows in both |
| EXCEPT | Rows in the first but not the second |

- Queries need the same number of compatible columns
- Oracle has historically used MINUS for EXCEPT
- INTERSECT ALL and EXCEPT ALL preserve duplicate counts where supported

## Deep Dive

**Joins go sideways, set operations go up and down**

A join adds columns by matching rows. A set operation combines whole rows from two queries that have the same shape. The engine matches columns by position, and the names come from the first query. If someone swaps two columns of the same type in one branch, nothing fails. First names appear under last names, or amounts under quantities. Always list columns explicitly, never SELECT *, because a new column in one table would otherwise break or shift the result.

**Why UNION ALL should be your default**

UNION must find duplicates, which means hashing or sorting every row of both inputs. UNION ALL just passes the rows along. More importantly, UNION can remove rows you need. Two identical sales, such as the same product, price and day, are two events, and UNION turns them into one. Use UNION only when removing duplicates is the goal.

**Sets and multisets**

Mathematical sets have no duplicates. SQL tables do. UNION, INTERSECT and EXCEPT treat rows as sets. UNION ALL keeps everything. INTERSECT ALL and EXCEPT ALL count duplicates: EXCEPT ALL of three copies minus one copy leaves two. This matters when you compare tables. If the source has a row twice and the target once, EXCEPT says they are equal. Compare counts as well.

**Nulls behave kindly here**

Set operations treat two nulls as equal, unlike the = operator. This makes EXCEPT a convenient null-safe comparison: rows that differ only between null and a value are found without special conditions.

**Types and precision**

Columns must be compatible, and the engine picks a common type. Combining an integer with a decimal is harmless. Combining text with a number may fail or convert in unexpected ways. Timestamps with and without a time zone deserve explicit casts. When comparing two systems, round or cast floating-point numbers first, or tiny differences will look like errors.

**Reconciliation: proving that two tables are the same**

A serious comparison has levels. Start cheap and go deeper only if needed.

1. Compare row counts
1. Compare totals and distinct keys
1. Compare per partition, to locate the difference
1. Compare hashes per row or EXCEPT in both directions
1. Explain each difference, not only its size

One direction is not enough. A EXCEPT B finds rows missing from B. It does not find extra rows in B.

**Combining sources safely**

When you stack data from several systems, add a source column and keep the original ID. The same number in two systems is two different things. Without the source, duplicates across systems cannot be told apart from true duplicates.

**EXCEPT misses duplicate counts**

```sql
CREATE TABLE a AS SELECT * FROM (VALUES (1), (1), (2)) AS t(id);
CREATE TABLE b AS SELECT * FROM (VALUES (1), (2)) AS t(id);

SELECT COUNT(*) AS except_difference FROM (SELECT id FROM a EXCEPT SELECT id FROM b) AS x;

SELECT COUNT(*) AS except_all_difference FROM (SELECT id FROM a EXCEPT ALL SELECT id FROM b) AS x;
```

**Result:** 0, then 1. EXCEPT ALL notices the extra copy.

## AWS and GCP

| Operation | AWS Redshift | GCP BigQuery |
|---|---|---|
| Remove duplicates | UNION | UNION DISTINCT |
| Keep duplicates | UNION ALL | UNION ALL |
| Rows in both | INTERSECT | INTERSECT DISTINCT |
| Difference | EXCEPT | EXCEPT DISTINCT |

## Examples

**UNION and UNION ALL**

```sql
CREATE TABLE web (email TEXT);
CREATE TABLE store (email TEXT);
INSERT INTO web VALUES ('ana@example.com'), ('rui@example.com');
INSERT INTO store VALUES ('ana@example.com'), ('eva@example.com');

SELECT COUNT(*) FROM (SELECT email FROM web UNION SELECT email FROM store) AS x;
SELECT COUNT(*) FROM (SELECT email FROM web UNION ALL SELECT email FROM store) AS x;
```

**Result:** 3, then 4

**INTERSECT and EXCEPT**

```sql
SELECT email FROM web INTERSECT SELECT email FROM store;
SELECT email FROM web EXCEPT SELECT email FROM store;
```

**Result:** Ana is in both. Rui is only on the web.

**Label sources**

```sql
SELECT email, 'web' AS source FROM web
UNION ALL
SELECT email, 'store' FROM store
ORDER BY email, source;
```

**Result:** four rows with their source

**Compare two tables in both directions**

```sql
SELECT 'web only' AS difference, email FROM (SELECT email FROM web EXCEPT SELECT email FROM store) AS a
UNION ALL
SELECT 'store only', email FROM (SELECT email FROM store EXCEPT SELECT email FROM web) AS b
ORDER BY email;
```

**Result:** Eva is store only, and Rui is web only.

**Compare duplicate counts too**

```sql
CREATE TABLE source_rows (id INTEGER);
CREATE TABLE target_rows (id INTEGER);
INSERT INTO source_rows VALUES (1), (1), (2);
INSERT INTO target_rows VALUES (1), (2);
SELECT id, SUM(source_count) AS source_count, SUM(target_count) AS target_count
FROM (
    SELECT id, 1 AS source_count, 0 AS target_count FROM source_rows
    UNION ALL
    SELECT id, 0, 1 FROM target_rows
) AS x
GROUP BY id HAVING SUM(source_count) <> SUM(target_count);
```

**Result:** ID 1 appears twice in source and once in target.

## Common Pitfalls

- Using UNION when duplicates must be kept
- Reordering columns in one query
- Expecting EXCEPT to compare duplicate counts
- Putting ORDER BY inside each branch without a need

## Interview Questions

**1. UNION or UNION ALL?**

UNION removes duplicates. UNION ALL keeps them and usually does less work.

**2. How do you compare two tables?**

Use EXCEPT both ways, and compare counts if duplicates matter.

**3. UNION or JOIN?**

UNION stacks rows. JOIN combines related columns.

## Interview Answers in Depth

**UNION or UNION ALL, and why?**

**Strong answer:** UNION ALL keeps every row and only concatenates. UNION removes duplicates, which costs a sort or hash and can delete legitimate identical rows. I use UNION ALL unless deduplication is the requirement, and even then I prefer to deduplicate explicitly by key.

**How do you check that a migrated table is identical?**

**Strong answer:** Counts, sums and distinct keys first, then per-partition comparison, then EXCEPT both ways or row hashes. I also compare duplicate counts, because EXCEPT treats rows as a set. I normalize types, time zones and floating-point precision before comparing, and I document accepted differences.

**Trap:** only comparing row counts. Two wrong tables can have equal counts.

**Find customers who bought in January but not in February.**

**Strong answer:** January customers EXCEPT February customers works and is readable. NOT EXISTS is equivalent and lets me return more columns. I would use distinct customers and half-open month ranges.

## Links

- Joins
- Reconciliation and Source-to-Target Checks
