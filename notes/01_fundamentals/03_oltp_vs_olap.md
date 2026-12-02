# OLTP vs OLAP

## Summary

**OLTP** systems run day-to-day operations with many small, fast transactions. **OLAP** systems analyze large amounts of data with fewer, heavier queries. Separating them protects applications and makes analysis faster.

## Key Concepts

| Aspect | OLTP | OLAP |
|---|---|---|
| Purpose | Run the business | Analyze the business |
| Typical work | Small reads and writes | Large scans and aggregations |
| Data | Current state | Current and historical |
| Model | Usually normalized | Often dimensional or wide |
| Storage | Usually row-based | Usually columnar |
| Priority | Low latency and correctness | Scan speed and throughput |
| Examples | PostgreSQL, MySQL, SQL Server | BigQuery, Redshift, Snowflake |

- **HTAP** systems aim to support both workloads in one platform
- Products can overlap: the workload matters more than the label

## Examples

**OLTP: find one order**

```text
SELECT order_id, status, total
FROM orders
WHERE order_id = 1042;
```

**OLAP: analyze a year of orders**

```text
SELECT customer_region, SUM(total) AS revenue
FROM fact_orders
WHERE order_date >= '2026-01-01'
AND order_date < '2027-01-01'
GROUP BY customer_region;
```

**SQL: an OLTP transaction that transfers money**

```sql
CREATE TABLE accounts (
    account_id INTEGER PRIMARY KEY,
    balance NUMERIC NOT NULL CHECK (balance >= 0)
);
INSERT INTO accounts VALUES (1, 100), (2, 50);

BEGIN;
UPDATE accounts SET balance = balance - 30 WHERE account_id = 1;
UPDATE accounts SET balance = balance + 30 WHERE account_id = 2;
COMMIT;

SELECT * FROM accounts ORDER BY account_id;
```

**Result:** balances are 70 and 80. Both updates are committed together.

**SQL: an OLAP query with a share of total**

```sql
CREATE TABLE fact_orders (region TEXT, order_date TEXT, total REAL);
INSERT INTO fact_orders VALUES
    ('North', '2026-01-05', 100), ('North', '2026-02-10', 200),
    ('South', '2026-01-20', 100);

SELECT
    region,
    SUM(total) AS revenue,
    ROUND(100.0 * SUM(total) / SUM(SUM(total)) OVER (), 1) AS pct
FROM fact_orders
GROUP BY region
ORDER BY region;
```

**Result:** North 300 (75.0%), South 100 (25.0%)

## Common Pitfalls

- Running heavy reports on a production database
- Using a warehouse for frequent single-row application updates
- Copying a normalized source model into a warehouse without considering users
- Assuming a read replica has no delay or operational cost

## Interview Questions

**1. What is the main difference between OLTP and OLAP?**

OLTP serves small operational transactions. OLAP serves analytical queries over many rows.

**2. Why is columnar storage useful for OLAP?**

Queries read only the needed columns, and similar values compress well.

**3. How does data move from OLTP to OLAP?**

Through batch extraction, change data capture or event streams.

**4. Can you run analytics on an OLTP database?**

Yes, at a small scale, but monitor the load and isolate it as it grows.

## Links

- Row vs Columnar Storage
- What a Data Warehouse Is
- Change Data Capture
