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

## Deep Dive

**Schema is a contract, data is its content**

DDL defines what is allowed to exist. DML changes what exists. The more rules you express in the schema, the fewer bugs can reach your data, because the database checks them for every writer, including the script someone runs by hand at midnight. A constraint is documentation that cannot become outdated.

**Constraints worth having**

NOT NULL, UNIQUE, PRIMARY KEY, FOREIGN KEY and CHECK each remove a class of errors. Analytical warehouses often accept primary and foreign keys but do not enforce them, so the same rules must become tests in your pipeline. The optimizer may still use such a declared key to simplify a query, and if the declaration is false the result can be wrong. Declaring a key you do not verify is worse than not declaring it.

**What a transaction really gives you**

Between BEGIN and COMMIT, your changes are invisible to others, under common isolation levels, and can be undone. The practical use in pipelines is atomic publication: delete yesterday's partition and insert the new one inside one transaction, and no reader ever sees an empty day. Keep transactions short, because they hold locks and can delay cleanup. And remember that a transaction covers the database only. An email sent or a file written inside it is not rolled back.

**DDL inside transactions**

PostgreSQL can roll back most DDL. Other databases commit automatically when you run DDL, so a migration that fails halfway leaves you halfway. Know which kind you have before you plan a deployment.

**DELETE, TRUNCATE and DROP, precisely**

DELETE removes chosen rows, records each change and can be slow for millions of rows. TRUNCATE removes everything quickly by releasing storage, has different locking, and may reset sequences or be blocked by foreign keys. DROP removes the table and its definition, permissions and often its dependants. After a big DELETE, many row stores do not give space back until maintenance runs. If you want to keep 5 percent of a table, creating a new table with those rows and swapping names is often faster than deleting 95 percent.

**Changing a live schema without downtime**

Use expand and contract. Add the new column as nullable, deploy code that writes both, backfill in small batches, verify, switch the readers, then remove the old column. Each step is reversible until the last one. Doing it in a single statement can lock the table, break running applications, and leave no way back. Some changes rewrite the whole table, such as changing a type, so test the duration on realistic data.

**Safe manual changes**

1. Run the condition as SELECT first and check the count
1. Start a transaction
1. Run the UPDATE or DELETE and compare the affected row count
1. Check a few rows
1. Commit only if everything matches, otherwise roll back

This habit has saved many careers.

**Bulk is different from many**

Inserting one million rows one at a time means one million round trips, log records and commits. Bulk loading sends them together, can postpone index maintenance, and is often a hundred times faster. In columnar warehouses, single-row inserts also create tiny files or blocks that slow every later read.

**Views, and what they do not do**

A view stores a query, not data. It is useful for a stable interface and for hiding columns, but it does not make a slow query fast, and a chain of views on views can hide enormous work. Check what a view expands to before you blame the database.

**Atomic replacement of one day**

```sql
CREATE TABLE daily (day DATE, total INTEGER);
INSERT INTO daily VALUES (DATE '2026-01-01', 10), (DATE '2026-01-02', 99);
BEGIN;
DELETE FROM daily WHERE day = DATE '2026-01-02';
INSERT INTO daily VALUES (DATE '2026-01-02', 20);
COMMIT;
BEGIN;
DELETE FROM daily;
ROLLBACK;
SELECT COUNT(*) AS days, SUM(total) AS total FROM daily;
```

**Result:** 2 days and 30. The replacement was kept and the accidental delete was undone.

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

## Interview Answers in Depth

**Difference between DELETE, TRUNCATE and DROP?**

**Strong answer:** DELETE removes selected rows, is transactional and logged per row. TRUNCATE removes all rows quickly, with different locking and restrictions, and whether it can be rolled back depends on the database. DROP removes the object itself. For rebuilding most of a large table, I often create a new one and swap.

**Trap:** stating that TRUNCATE can never be rolled back. In PostgreSQL and SQL Server it can.

**How would you add a required column to a billion-row production table?**

**Strong answer:** Expand and contract. Add it nullable, or with a default if the platform does that without rewriting. Deploy writers, backfill in batches while monitoring locks and replication lag, validate, then enforce NOT NULL in the least blocking way the database offers. I test the timing on a copy and prepare a rollback for each step.

**You ran an UPDATE without WHERE in production. What now?**

**Strong answer:** If the transaction is open, roll back. If it is committed, stop writers if needed to prevent further damage, tell the team immediately, and restore the affected data from point-in-time recovery, time travel or a backup into a side table, then repair by key. Afterwards I fix the cause: least privilege, reviewed scripts and safe-update settings.

**Trap:** hiding it or trying to repair quietly.

## Links

- ACID and Transactions
- Schema Evolution
