# Denormalization

## Summary

Denormalization deliberately stores redundant or precomputed data to make **reads simpler or faster**. The cost is extra storage and the work of keeping copies correct.

## Key Concepts

| Technique | Benefit | Cost |
|---|---|---|
| Copy attributes | Fewer joins | Updates in several places |
| Pre-aggregate | Faster reports | Refresh logic |
| Nested data | Keeps related records together | Harder partial updates |
| Wide table | Easy analysis | Duplication and unclear grain |

- Normalize first to understand dependencies, then denormalize for a measured need
- Preserve an authoritative source and a way to rebuild

## Deep Dive

**Denormalization is a debt with interest**

You store a fact in more than one place and gain speed or simplicity. In exchange, you accept the duty to keep the copies equal. That duty is the interest, and it is paid on every change, for as long as the copy exists. The decision is good when reads are far more frequent than changes, and when the duty is automated and checked. It is bad when someone adds a column because a join was inconvenient one afternoon.

**First ask whether you need it**

Before denormalizing, check the plan. Slow joins are often caused by missing indexes, wrong types, stale statistics, unnecessary columns or a fan-out. Fixing those keeps one truth. Denormalize when the model is right, the query is right, and the read is still too slow, too expensive or too complex for its users. In analytics, usability is a legitimate reason by itself: a table that analysts understand prevents more errors than a pure one they misuse.

**The main forms, and what each one costs**

| Form | Example | Keeping it correct |
|---|---|---|
| Copied attribute | Customer name on the order | Update rule or a deliberate snapshot |
| Derived value | Order total | Recalculate on change, reconcile |
| Pre-aggregation | Daily sales | Rebuild affected periods |
| Pre-join | Wide order table | Rebuild when any parent changes |
| Nested children | Items inside an order | Rewrite the whole document |
| Duplicate layout | Same data sorted another way | Write to both |

**Snapshot or copy? Decide and document**

A copied customer city can mean two things. As a copy, it should always equal the customer's current city. As a snapshot, it is the city at the time of the order and must never change. The column looks the same in both cases. Many data-quality incidents come from one team treating it as a copy and another as a snapshot. Put the meaning in the name, such as shipping_city_at_order or current_customer_city.

**Who keeps it consistent?**

There are four common mechanisms. A database transaction updates both places together: strong, but couples writers. A trigger does it automatically: reliable but hidden. An asynchronous process reacts to change events: scalable but briefly inconsistent. A scheduled rebuild recreates the copy: simple and robust, but only as fresh as its schedule. In data platforms, the scheduled or incremental rebuild is the default, because a copy that can be rebuilt from scratch can always be repaired.

**Rebuildability is the safety net**

Ask one question about every denormalized table: if it were deleted, could we recreate it exactly? If yes, it is a cache and mistakes are cheap. If no, it has become a source of truth without the protection of one. A pre-aggregated table whose detail was deleted is no longer a denormalization. It is the only record, and its errors are permanent.

**Pre-aggregation and the additivity trap**

Daily revenue per store can be summed to a month. Daily distinct customers cannot. If you pre-aggregate at one grain, you also decide which questions become impossible. Store additive parts, such as sums and counts, keep the detail as long as it is needed, and use mergeable sketches for approximate distinct counts.

**Cascading change: the hidden cost of wide tables**

If a product category changes and you copied it into a billion rows, the update touches all of them. In columnar storage that means rewriting many files. Type 1 changes of popular attributes are therefore the enemy of wide tables. Options are to keep fast-changing attributes in a small dimension and join at query time, to rebuild only recent partitions and accept old values as history, or to present a view that combines both.

**Nested data**

Placing items inside the order in an array of structures avoids a join and keeps related data together, which suits BigQuery and similar engines. It is excellent when the child belongs to one parent and is read with it. It is poor when children are updated alone, referenced from elsewhere, or unlimited in number. And each level of unnesting multiplies rows, so parent measures must not be summed after it.

**Monitor the copies**

A denormalized table without reconciliation is a guess. Compare counts and totals with the source, sample rows, record the time of the last rebuild, and alert on differences. The check should be independent of the code that builds the copy. If both share the same wrong join, they will agree on the wrong number.

**Copy versus snapshot**

```sql
CREATE TABLE customers AS SELECT 1 AS id, 'Porto' AS city;
CREATE TABLE orders AS SELECT 10 AS order_id, 1 AS customer_id, 'Porto' AS city_at_order;
UPDATE customers SET city = 'Lisbon' WHERE id = 1;

SELECT o.city_at_order, c.city AS current_city, o.city_at_order IS DISTINCT FROM c.city AS differs
FROM orders AS o JOIN customers AS c ON c.id = o.customer_id;
```

**Result:** Porto, Lisbon, true. As a snapshot this is correct. As a copy it is a bug. The name makes the intention clear.

## AWS and GCP

| Technique | AWS | GCP |
|---|---|---|
| Materialized view | Redshift materialized views | BigQuery materialized views |
| Nested data | Redshift SUPER | BigQuery STRUCT and ARRAY |
| Scheduled aggregate | Redshift scheduled query, dbt | BigQuery scheduled query, Dataform, dbt |
| Single-table design | DynamoDB | Firestore documents |

## Examples

**SQL: build a reporting table**

```sql
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, city TEXT);
CREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER, total REAL);
INSERT INTO customers VALUES (1, 'Porto'), (2, 'Lisbon');
INSERT INTO orders VALUES (10, 1, 50), (11, 1, 30), (12, 2, 20);

CREATE TABLE order_report AS
SELECT o.order_id, o.total, o.customer_id, c.city
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id;

SELECT city, SUM(total) AS revenue FROM order_report GROUP BY city ORDER BY city;
```

**Result:** Lisbon 20, Porto 80

**SQL: create an aggregate**

```sql
CREATE TABLE customer_totals AS
SELECT customer_id, COUNT(*) AS orders, SUM(total) AS revenue
FROM orders
GROUP BY customer_id;

SELECT * FROM customer_totals ORDER BY customer_id;
```

**Result:** customer 1 has 2 orders and 80. Customer 2 has 1 order and 20.

**SQL: reconcile it with the source**

```sql
SELECT
    (SELECT SUM(total) FROM orders) AS source_total,
    (SELECT SUM(revenue) FROM customer_totals) AS report_total;
```

**Result:** both are 100.

## Common Pitfalls

- Denormalizing before measuring a problem
- Copying changing values without defining current or historical meaning
- Refreshing only part of a dependent dataset
- Joining an aggregate back to detail and double counting

## Interview Questions

**1. Why denormalize?**

To improve read performance or usability when the trade-off is worthwhile.

**2. What is the main risk?**

Copies can become stale or inconsistent.

**3. How do you keep a denormalized table correct?**

Use one authoritative source, defined refreshes, tests and a rebuild path.

## Interview Answers in Depth

**When would you denormalize?**

**Strong answer:** When reads greatly outnumber changes and I have measured that a normalized design is too slow, costly or complex for its users. I keep one authoritative source, choose how copies stay correct, make the result rebuildable, and monitor differences. In analytics, wide or dimensional models are normal because one pipeline controls the writes.

**Follow-up: how do you keep it consistent?** Prefer rebuild or incremental recomputation from the source, with reconciliation. Use transactions only when immediate consistency is really required.

**Trap:** saying joins are slow. Joins are often fast. State the measured cause.

**A popular wide table shows outdated customer names. Options?**

**Strong answer:** First I ask whether the name should be current or historical. If current, I can rebuild the affected rows, join the small dimension at query time through a view, or schedule a rebuild with a defined freshness. If historical, the values are right and I need a clearer name and documentation.

**How is denormalization different from caching?**

**Strong answer:** A cache is a disposable copy with an invalidation rule. A denormalized table is a designed part of the model that others depend on. I try to give it the good property of a cache, that it can be deleted and rebuilt.

## Links

- One Big Table and Wide Tables
- Materialized Views and Caching
