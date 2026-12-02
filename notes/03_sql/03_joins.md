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

## Links

- Entities, Relationships and Cardinality
- Joins and Broadcast Joins
