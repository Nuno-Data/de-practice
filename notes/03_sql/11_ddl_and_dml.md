# DDL and DML

## Summary

**DDL** defines database objects. **DML** changes the rows inside them. Constraints and transactions help protect both.

## Key Concepts

| Group | Examples |
|---|---|
| DDL | CREATE, ALTER, DROP |
| DML | INSERT, UPDATE, DELETE, MERGE |
| Query | SELECT |
| Transaction control | BEGIN, COMMIT, ROLLBACK |
| Access control | GRANT, REVOKE |

- TRUNCATE removes all rows, with behavior that varies by database
- Transaction support for DDL varies by platform

## AWS and GCP

| Workload | AWS | GCP |
|---|---|---|
| Transactions | RDS, Aurora | Cloud SQL, AlloyDB, Spanner |
| Warehouse changes | Redshift | BigQuery |
| Infrastructure | CloudFormation, Terraform | Infrastructure Manager, Terraform |

## Examples

**Create protected tables**

```sql
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    email TEXT NOT NULL UNIQUE
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers (customer_id),
    total NUMERIC NOT NULL CHECK (total >= 0),
    status TEXT NOT NULL DEFAULT 'new'
);
```

**Insert, update and delete**

```sql
INSERT INTO customers (customer_id, email) VALUES (1, 'ana@example.com');
INSERT INTO orders (order_id, customer_id, total) VALUES (10, 1, 50), (11, 1, 20);
UPDATE orders SET status = 'paid' WHERE order_id = 10;
DELETE FROM orders WHERE order_id = 11;
SELECT * FROM orders;
```

**Result:** order 10 is paid, and order 11 is gone.

**Roll back a mistake**

```sql
BEGIN;
UPDATE orders SET total = 0;
ROLLBACK;
SELECT total FROM orders WHERE order_id = 10;
```

**Result:** 50

**Insert from a query**

```sql
CREATE TABLE paid_orders (order_id INTEGER PRIMARY KEY, total NUMERIC);
INSERT INTO paid_orders (order_id, total)
SELECT order_id, total FROM orders WHERE status = 'paid';
SELECT COUNT(*) FROM paid_orders;
```

**Result:** 1

**Add and backfill a column**

```sql
ALTER TABLE orders ADD COLUMN currency TEXT;
UPDATE orders SET currency = 'EUR' WHERE currency IS NULL;
SELECT order_id, currency FROM orders;
```

**Result:** order 10, EUR

**Return changed rows (SQLite and PostgreSQL)**

```sql
UPDATE orders SET status = 'shipped' WHERE order_id = 10 RETURNING order_id, status;
```

**Result:** 10, shipped

**Create a view**

```sql
CREATE VIEW order_summary AS
SELECT customer_id, COUNT(*) AS orders FROM orders GROUP BY customer_id;
SELECT * FROM order_summary;
```

**Result:** customer 1 has one order.

## Common Pitfalls

- Running UPDATE or DELETE without checking the WHERE clause
- Relying on column order in INSERT
- Dropping an object without checking dependencies
- Adding a required column without planning existing rows

## Interview Questions

**1. DELETE, TRUNCATE or DROP?**

DELETE removes selected rows, TRUNCATE removes all rows, and DROP removes the object.

**2. What is a transaction?**

A unit of work that commits or rolls back together.

**3. How do you change a production schema safely?**

Add compatible structures, backfill, verify, switch users, then remove old parts.

## Links

- ACID and Transactions
- Schema Evolution
