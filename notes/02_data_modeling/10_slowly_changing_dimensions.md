# Slowly Changing Dimensions

## Summary

Slowly changing dimensions define what happens when **descriptive data changes**. The choice depends on whether reports need current values, historical values or both.

## Key Concepts

| Type | Behavior | Use |
|---|---|---|
| 0 | Keep original | Original signup channel |
| 1 | Overwrite | Correct a spelling |
| 2 | Add a version row | Track city history |
| 3 | Keep a previous column | Compare one prior value |
| 4 | Separate history or mini-dimension | Fast-changing attributes |
| 6 | Combine 1, 2 and 3 | Historical and current views |

Definitions of Type 4 vary between sources, so state which one you mean.

Use half-open dates: valid_from is included and valid_to is excluded.

## Deep Dive

**The problem behind the technique**

A source system usually stores only what is true now. When a customer moves from Porto to Lisbon, the old city is overwritten and lost. An analyst then asks for last year's revenue by city. If you join old orders to today's customer table, history silently changes: every old Porto order becomes a Lisbon order. Nobody receives an error, and last year's report no longer matches the one the board saw. Slowly changing dimensions exist to make this choice on purpose instead of by accident.

**The question to ask the business**

Do not ask "which SCD type do you want?" Ask: when this attribute changes, should past results use the old value, the new value, or must we be able to show both? Three different answers are all legitimate. A corrected spelling should apply everywhere, so overwrite it. A sales region used for commissions must stay as it was at the time, so keep history. A reorganization may need both views, so that managers can compare old and new structures.

**How Type 2 really works**

Type 2 splits one business entity into several versions. The business key, such as customer 7, stays the same. Each version gets its own surrogate key, such as 101 and 102. The fact table stores the surrogate key that was valid when the event happened. From then on a simple key join gives the correct history, without any date logic in reports.

This explains why surrogate keys matter so much here. If facts stored only customer 7, every query would need a date-range join, which is slower and easy to get wrong. The date logic is done once, by the pipeline, when the fact is loaded.

**Why half-open intervals**

Store valid_from as included and valid_to as excluded. The end of one version then equals the start of the next. There is no gap and no overlap, and it does not matter whether the column is a date or a timestamp. If you instead end a version at 23:59:59, an event in the last fraction of a second belongs to no version. The current row can use a null end or a far-future date. A null is honest but needs extra logic. A far date makes simple comparisons work but must never be shown to users as a real date.

**The load, step by step**

1. Take the new source state and keep one row per business key
1. Compare tracked attributes with the current version, treating nulls correctly
1. If nothing tracked changed, do nothing, which makes reruns safe
1. If a Type 1 attribute changed, update it according to the agreed rule
1. If a Type 2 attribute changed, end the current version and insert a new one
1. Do both writes in one transaction
1. Test that each key has one current row and no overlaps

Comparing many columns is slow and error-prone, so teams often compare a hash of the tracked attributes. The hash must handle nulls, spacing and separators consistently, or it will either miss changes or invent them.

**The hard case: changes that arrive late**

Suppose on March 10 you learn that the customer moved on February 15. You already loaded the orders from February 15 to March 10 against the Porto version. Closing Porto on March 10 is wrong. You must end Porto on February 15, start Lisbon on February 15, and then repair the facts in between, which still hold the old surrogate key. Many teams forget that last step. This is also why event time and load time should be separate columns: valid_from says when it was true, and loaded_at says when you knew.

**The other hard case: the dimension is late**

A fact can arrive before its customer. If you drop it, revenue is wrong. A common approach is to insert a placeholder version for that business key, load the fact against it, and fill in the attributes when the customer arrives. An agreed Unknown member is simpler, but the fact then needs repair later.

**When Type 2 is the wrong tool**

If an attribute changes every few minutes, Type 2 creates a row explosion and the dimension becomes nearly as large as the fact. Put such values on the fact, or in a smaller separate dimension. Also decide per attribute. Tracking every column because it is easy creates versions nobody needs, and it makes counting customers harder, because rows are versions and not people.

**Prove it with a late change**

```sql
CREATE TABLE dim (customer_key INTEGER, customer_id INTEGER, city VARCHAR, valid_from DATE, valid_to DATE);
CREATE TABLE fact (order_id INTEGER, customer_id INTEGER, order_date DATE, customer_key INTEGER);
INSERT INTO dim VALUES (101, 7, 'Porto', DATE '2025-01-01', NULL);
INSERT INTO fact VALUES (1, 7, DATE '2026-02-01', 101), (2, 7, DATE '2026-02-20', 101);

BEGIN;
UPDATE dim SET valid_to = DATE '2026-02-15' WHERE customer_key = 101;
INSERT INTO dim VALUES (102, 7, 'Lisbon', DATE '2026-02-15', NULL);
UPDATE fact SET customer_key = 102 WHERE customer_id = 7 AND order_date >= DATE '2026-02-15';
COMMIT;

SELECT f.order_id, d.city FROM fact AS f JOIN dim AS d ON d.customer_key = f.customer_key ORDER BY f.order_id;
```

**Result:** order 1 stays in Porto and order 2 moves to Lisbon, because the fact was repaired too.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Capture changes | DMS, zero-ETL history where supported | Datastream |
| Apply changes | Redshift MERGE, Glue, EMR | BigQuery MERGE, Dataform |
| Snapshots | dbt snapshots on Redshift | dbt snapshots on BigQuery |

## Examples

**SQL: Type 1**

```sql
CREATE TABLE customer_type1 (customer_id INTEGER PRIMARY KEY, name TEXT);
INSERT INTO customer_type1 VALUES (7, 'Anna');
UPDATE customer_type1 SET name = 'Ana' WHERE customer_id = 7;
SELECT * FROM customer_type1;
```

**Result:** only Ana remains.

**SQL: Type 2**

```sql
CREATE TABLE dim_customer (
    customer_key INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    city TEXT NOT NULL,
    valid_from TEXT NOT NULL,
    valid_to TEXT,
    is_current INTEGER NOT NULL
);
INSERT INTO dim_customer VALUES (1, 7, 'Porto', '2025-01-01', NULL, 1);

BEGIN;
UPDATE dim_customer
SET valid_to = '2026-03-01', is_current = 0
WHERE customer_id = 7 AND is_current = 1 AND city <> 'Lisbon';

INSERT INTO dim_customer
SELECT 2, 7, 'Lisbon', '2026-03-01', NULL, 1
WHERE NOT EXISTS (
    SELECT 1 FROM dim_customer WHERE customer_id = 7 AND is_current = 1
);
COMMIT;

SELECT customer_key, city, valid_from, valid_to FROM dim_customer ORDER BY customer_key;
```

**Result:** Porto ends and Lisbon starts on March 1. Running the change again adds nothing.

**SQL: join facts to the version valid at the time**

```sql
CREATE TABLE stg_orders (order_id INTEGER, customer_id INTEGER, order_date TEXT);
INSERT INTO stg_orders VALUES (10, 7, '2026-02-28'), (11, 7, '2026-03-01');
SELECT o.order_id, d.city
FROM stg_orders AS o
JOIN dim_customer AS d
  ON d.customer_id = o.customer_id
 AND o.order_date >= d.valid_from
 AND (o.order_date < d.valid_to OR d.valid_to IS NULL)
ORDER BY o.order_id;
```

**Result:** order 10 uses Porto, and order 11 uses Lisbon.

**SQL: find overlapping versions**

```sql
SELECT a.customer_id, a.customer_key, b.customer_key
FROM dim_customer AS a
JOIN dim_customer AS b
  ON a.customer_id = b.customer_id AND a.customer_key < b.customer_key
 AND a.valid_from < COALESCE(b.valid_to, '9999-12-31')
 AND b.valid_from < COALESCE(a.valid_to, '9999-12-31');
```

**Result:** no rows, so the versions do not overlap.

## Common Pitfalls

- Tracking every column as Type 2
- Allowing gaps, overlaps or several current rows
- Using the current version for historical facts
- Comparing nullable values without null-safe logic
- Ignoring late changes

## Interview Questions

**1. What is the difference between Type 1 and Type 2?**

Type 1 overwrites. Type 2 keeps versions.

**2. How do you make a Type 2 load safe to rerun?**

Compare with the current version, change only different rows, and write atomically.

**3. How do you find the correct version for a fact?**

Match its event date to the version's validity interval.

## Interview Answers in Depth

**Explain Type 2 and how you would implement it.**

**Strong answer:** Type 2 keeps history by adding a version row when a tracked attribute changes. Each version has a surrogate key, the business key, half-open validity dates and a current flag. The load compares the source with the current version. If a tracked value changed, I end the old row and insert a new one in the same transaction. If nothing changed I do nothing, so reruns are safe. Facts store the surrogate key valid at event time. I test for one current row per key, no overlaps, no gaps where they are not allowed, and no orphan facts.

**Follow-up: how do you detect changes?** Null-safe column comparison, or a consistent hash of tracked attributes.

**Follow-up: how do you count customers?** Distinct business keys, or only current rows for today's count, because rows are versions.

**Trap:** forgetting that the fact must point at the right version.

**A change arrives three weeks late. What happens?**

**Strong answer:** I use the date the change became true, not the load date. I find the version covering that date, split its interval, insert the new version, and repair any facts loaded against the old key in that period. I keep load time separately for audit. If repairing published results is not allowed, I agree on a correction policy with the business, because then it is a reporting decision and not only a technical one.

**Trap:** closing the old row at the load date.

**Why not just store daily snapshots of the dimension?**

**Strong answer:** That is a valid design. Snapshots are simple, easy to rebuild, and easy to query by date, and storage is often cheap. The cost is repeated rows and larger joins, and change points must be derived. Type 2 stores only changes and gives exact periods, but the load logic is harder. For a small dimension I would seriously consider snapshots. For a large, rarely changing one I prefer Type 2.

**Trap:** claiming Type 2 is always correct. Showing the trade-off is what interviewers look for.

**Which attributes would you track for a customer?**

**Strong answer:** Only those whose past value changes a decision, such as region or segment. Name corrections would be Type 1, the original signup channel Type 0, and fast-changing scores would go elsewhere. I would confirm each with the people who use the reports.

## Links

- MERGE and Upserts
- Snapshots
