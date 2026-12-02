# Joins

## Summary

Joins combine related rows. Before joining, know the **grain and uniqueness** of both sides so that rows are not lost or multiplied unexpectedly.

## Key Concepts

| Join | Keeps |
|---|---|
| INNER | Matching rows |
| LEFT | All left rows and matches |
| RIGHT | All right rows and matches |
| FULL | All rows from both sides |
| CROSS | Every combination |
| SELF | A table joined to itself |
| SEMI | Left rows with a match |
| ANTI | Left rows without a match |

- EXISTS expresses a semi join, and NOT EXISTS expresses an anti join

## Deep Dive

**A better mental model than circles**

Joins are often drawn as overlapping circles. That picture hides the most important fact: a join works on pairs of rows, not on sets of keys. Think instead that the database considers every possible pair of a left and a right row and keeps the pairs where the condition is true. An inner join returns those pairs. A left join also adds each left row that found no partner, with nulls on the right. From this model you can predict the number of rows, which the circles cannot tell you.

**Predicting the row count**

For each key, multiply the matches. If a key appears 3 times on the left and 4 times on the right, it produces 12 rows. The total is the sum of those products over all keys. If the key is unique on the right side, each left row matches at most once, so a left join returns exactly as many rows as the left table. That single check, is the key unique on the side I am looking things up in, prevents most join bugs in data engineering.

**Why totals become wrong without an error**

Take one order of 100 EUR with 2 payments and 3 items. Joining orders to both gives 2 times 3, or 6 rows, and the sum of the order total becomes 600. Nothing fails. Adding DISTINCT may hide the symptom, but it can also remove genuine rows, such as two real payments of the same amount. The correct fix is to bring each side to the same grain first: one row per order for payments and one row per order for items, then join.

**ON and WHERE are not interchangeable**

In an inner join, moving a condition between ON and WHERE does not change the result. In a left join it does. ON decides which right rows may match. WHERE runs after the unmatched rows have been added, and a condition on a right column is not true for nulls, so those rows disappear and the left join behaves like an inner join. If you want customers without paid orders to stay, put the paid condition in ON.

**Null keys never match**

A comparison with null is unknown, so a row with a null key finds no partner, not even another null. In an inner join it vanishes. In a left join it stays, unmatched. This is also a performance issue: in a distributed system, many null keys can hash to the same worker and create a huge slow partition even though they match nothing. Handling them separately is a useful fix.

**How the engine really does it**

| Algorithm | How it works | Good when |
|---|---|---|
| Nested loop | For each left row, look for matches | One side is small, or an index makes lookups cheap |
| Hash join | Build a hash table on one side, probe with the other | Equality join, and the build side fits in memory |
| Merge join | Walk two sorted inputs together | Inputs are already sorted, or both are very large |

With n left rows and m right rows, a plain nested loop compares about n times m pairs. A hash join reads each side about once, so its work grows with n plus m, provided the hash table fits. If it does not, the engine splits both sides into smaller pieces and may use disk. A merge join must sort unless the data is already in order. An inequality condition, such as a date range, often rules out a plain hash join, which is why range joins can be surprisingly slow.

**Why a join is sometimes slow although the query looks simple**

The optimizer chooses from estimates. If statistics are stale or columns are correlated, it may expect 10 rows and receive 10 million, so a nested loop that looked cheap becomes a disaster. When you read a plan, compare estimated and actual rows first. A large difference is usually the real problem, and the slow operator is only where it becomes visible. Different data types on the two keys can also force a conversion and prevent the use of an index.

**Joins across machines**

In a distributed engine, matching keys must meet on the same worker. A broadcast join copies the small table everywhere, so the large one does not move. A shuffle join sends both sides across the network by key. Broadcast avoids the most expensive step, but the small side must truly fit in memory. With a shuffle, one very frequent key sends most of the work to one worker. Adding machines does not help, because that key still lives on one of them.

**Semi and anti joins**

Often you do not want columns from the other table. You only want to know whether a match exists. EXISTS expresses this, never multiplies rows, and can stop at the first match. NOT EXISTS is the safe way to find missing matches. NOT IN becomes dangerous with nulls: if the list contains one null, no row can be proven absent, and the result is empty.

**Your checklist before every join**

1. What does one row mean on each side?
1. Is the key unique where I expect it to be?
1. Can the key be null, and are the types equal?
1. How many rows should come out?
1. Do the totals still match the source afterwards?

**See the multiplication and the fix**

```sql
CREATE TABLE orders AS SELECT 1 AS order_id, 100 AS total;
CREATE TABLE payments AS SELECT * FROM (VALUES (1, 60), (1, 40)) AS t(order_id, amount);
CREATE TABLE items AS SELECT * FROM (VALUES (1, 'A'), (1, 'B'), (1, 'C')) AS t(order_id, sku);

SELECT COUNT(*) AS row_count, SUM(o.total) AS wrong_total
FROM orders AS o JOIN payments AS p USING (order_id) JOIN items AS i USING (order_id);

WITH p AS (SELECT order_id, SUM(amount) AS paid FROM payments GROUP BY order_id),
     i AS (SELECT order_id, COUNT(*) AS item_count FROM items GROUP BY order_id)
SELECT o.total, p.paid, i.item_count FROM orders AS o JOIN p USING (order_id) JOIN i USING (order_id);
```

**Result:** the first query gives 6 rows and 600. The second gives 100, 100 and 3.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Warehouse joins | Redshift | BigQuery |
| Reduce movement | Distribution keys, ALL distribution | Smaller inputs, clustering, broadcast joins |
| Query across systems | Redshift federated queries, Athena federated query | BigQuery federated queries |

## Examples

**Inner and left joins**

```sql
CREATE TABLE customers (customer_id INTEGER, name TEXT);
CREATE TABLE orders (order_id INTEGER, customer_id INTEGER, total REAL);
INSERT INTO customers VALUES (1, 'Ana'), (2, 'Rui'), (3, 'Eva');
INSERT INTO orders VALUES (10, 1, 50), (11, 1, 30), (12, 2, 20), (13, 99, 5);

SELECT c.name, o.order_id
FROM customers AS c INNER JOIN orders AS o ON o.customer_id = c.customer_id
ORDER BY o.order_id;

SELECT c.name, o.order_id
FROM customers AS c LEFT JOIN orders AS o ON o.customer_id = c.customer_id
ORDER BY c.name, o.order_id;
```

**Result:** the left join also keeps Eva with a null order.

**Anti join: customers without orders**

```sql
SELECT c.name FROM customers AS c
WHERE NOT EXISTS (SELECT 1 FROM orders AS o WHERE o.customer_id = c.customer_id);
```

**Result:** Eva

**Full join: reconcile both sides**

```sql
SELECT c.customer_id AS customer, o.order_id
FROM customers AS c FULL OUTER JOIN orders AS o ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL OR o.order_id IS NULL
ORDER BY o.order_id;
```

**Result:** customer 3 has no order, and order 13 has no customer.

**Keep a left join by filtering in ON**

```sql
SELECT c.name, o.order_id
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id AND o.total >= 40
ORDER BY c.name;
```

**Result:** Ana has 10, while Eva and Rui remain with null.

**Avoid multiplication by aggregating first**

```sql
CREATE TABLE payments (customer_id INTEGER, amount REAL);
INSERT INTO payments VALUES (1, 40), (1, 40);
WITH o AS (SELECT customer_id, SUM(total) AS ordered FROM orders GROUP BY customer_id),
     p AS (SELECT customer_id, SUM(amount) AS paid FROM payments GROUP BY customer_id)
SELECT c.name, o.ordered, p.paid
FROM customers AS c
LEFT JOIN o ON o.customer_id = c.customer_id
LEFT JOIN p ON p.customer_id = c.customer_id
WHERE c.customer_id = 1;
```

**Result:** Ana ordered 80 and paid 80.

**Self join: employee and manager**

```sql
CREATE TABLE employees (id INTEGER, name TEXT, manager_id INTEGER);
INSERT INTO employees VALUES (1, 'Mia', NULL), (2, 'Leo', 1);
SELECT e.name, m.name AS manager
FROM employees AS e LEFT JOIN employees AS m ON m.id = e.manager_id ORDER BY e.id;
```

**Result:** Mia has no manager, and Leo reports to Mia.

## Common Pitfalls

- Filtering the right side of a left join in WHERE by accident
- Joining on non-unique keys
- Hiding duplicates with DISTINCT instead of fixing the join
- Using NOT IN when the subquery can return NULL

## Interview Questions

**1. What is the difference between ON and WHERE in a left join?**

ON controls matches. A right-side WHERE filter can remove unmatched rows.

**2. How do you find missing matches?**

Use NOT EXISTS or a left join with an IS NULL test on a required right-side key.

**3. Why did a join increase row count?**

At least one join key matched several rows.

## Interview Answers in Depth

**Your revenue doubled after you added a join. How do you investigate?**

**Strong answer:** I suspect row multiplication. I compare the row count before and after the join, then check whether the join key is unique on the side I added, with GROUP BY and HAVING COUNT greater than 1. I ask what one row means on each side. If the duplicates are errors, I fix them at the source or deduplicate with a deterministic rule. If they are legitimate, I aggregate that side to the target grain before joining. Then I reconcile the total with the source and add a uniqueness test, so it cannot return silently.

**Follow-up: why not DISTINCT?** It can hide the cause and remove valid rows.

**Trap:** fixing the number without explaining the grain.

**A left join is losing rows. Why?**

**Strong answer:** The usual cause is a WHERE condition on a right-side column. It is evaluated after the unmatched rows are added and is not true for nulls. I move the condition into ON, or handle null explicitly. I also check whether a later inner join on a right-side column removes them.

**Trap:** assuming the data is missing before reading the query.

**What join algorithms do you know, and when is each used?**

**Strong answer:** Nested loop, hash and merge. Nested loop suits a small outer input with a cheap indexed lookup. Hash suits equality joins where the build side fits in memory, and it is common in analytics. Merge suits sorted inputs or very large ones. In distributed engines I also consider broadcast against shuffle. I let the optimizer choose, but I check estimated against actual rows when it chooses badly.

**Follow-up: what makes a hash join slow?** A build side larger than memory, or a skewed key.

**One Spark join task runs for an hour and the others for a minute. Why?**

**Strong answer:** That is typical of key skew. I check task input sizes, then count the most frequent keys, including null and default values. Options are to filter keys that cannot match, broadcast the other side if it fits, let adaptive execution split the partition, treat the hot keys separately, or salt. I pick the simplest that works, because salting adds complexity.

**Trap:** answering only "add more executors".

**Difference between NOT IN and NOT EXISTS?**

**Strong answer:** They can give different results when the subquery returns nulls. One null makes NOT IN unknown for every row that has no match, so nothing is returned. NOT EXISTS tests for a matching row and behaves as people expect, so I use it.

## Links

- Entities, Relationships and Cardinality
- Joins and Broadcast Joins
