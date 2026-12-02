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

## Deep Dive

**The core idea: two opposite questions**

Every database answers one of two kinds of question. An operational question is about one thing right now: what is the status of order 1042? An analytical question is about many things over time: how did revenue per region change this year? The first touches a handful of rows and must be instant and correct, because a customer is waiting. The second touches millions of rows but only a few of their columns, and a person can wait a few seconds for it. OLTP and OLAP systems are what you get when you optimize fully for one of those questions, and almost every difference between them follows from that choice.

**Why the physical layout decides everything**

A disk or object store does not read single values. It reads blocks or pages. A row store places all columns of one order next to each other, so reading or updating that order touches very few pages. That is ideal for OLTP. But to sum one column over 100 million orders, it must also pull every other column on those pages into memory, then throw them away.

A column store turns this around. All totals sit together, all regions sit together. The sum reads only the totals. Because neighboring values have the same type and are often similar, they compress well, so there is even less to read. The engine can also process values in batches that suit modern processors. The price appears when you change data: updating one order means touching a separate place for every column, usually inside compressed blocks that must be rewritten. This is why analytical systems prefer large batches to single-row changes.

**A worked estimate you can do in an interview**

Take 100 million orders with 20 columns of about 8 bytes each. The table holds about 16 GB before compression. A query that needs two columns reads about 1.6 GB in a column store, which is 10 times less. If those columns compress about 4 to 1, it reads roughly 0.4 GB, which is 40 times less than the full table. Now add a date filter that keeps one month of twelve and a layout that allows skipping: roughly 0.03 GB. No faster machine gives you a gain like that. Layout does.

**Why normalization fits one and not the other**

OLTP data is normalized so that each fact has one home. When a customer changes their email, one row changes, and the database can protect the rule with constraints. Analytical questions would then need many joins over huge tables, so OLAP models deliberately repeat descriptive data in dimensions or wide tables. Repetition is dangerous when many users edit data, but analytical tables are written by a controlled pipeline, so the risk is manageable.

**Concurrency is a different problem in each**

An OLTP system may serve thousands of short transactions per second. Its hard problems are locks, isolation, connection limits and the write-ahead log. An OLAP system may run only dozens of queries, but each can use every core it is given. Its hard problems are memory for joins and sorts, moving data between nodes, skew, and deciding who gets capacity. This is why connection pooling dominates OLTP discussions, while queues and workload management dominate OLAP ones.

**What really goes wrong when you mix them**

A long report on a production row store can push hot pages out of memory, so normal requests start reading from disk. In databases that use MVCC, a long-running query can also hold back the cleanup of old row versions, so tables and indexes grow. The visible symptom is not a failed report. It is a checkout page that became slow for everybody.

A read replica helps, but it is not a full answer. It still uses a row layout, so scans remain expensive. It can lag behind, so reports may disagree with the application. And conflicts between long queries and replicated changes may cancel queries or delay replication, depending on the database.

**Choosing the boundary**

| Situation | Reasonable choice |
|---|---|
| Small data, few reports | Run analytics on the OLTP database, with limits |
| Reports hurt the application | Read replica first, then a warehouse |
| Several sources must be combined | Warehouse |
| Analytics must be seconds old | CDC or streaming into an analytical store |
| One system must do both | Evaluate HTAP, with realistic tests |

Moving data creates a new responsibility. You now have two copies that can disagree, so you need freshness targets, reconciliation and an owner for the pipeline.

**Common misunderstanding**

OLTP and OLAP are workloads, not products. PostgreSQL can answer analytical questions, and a warehouse can store single rows. The right question is which access pattern dominates and what happens to the other users when you run it.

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

## Interview Answers in Depth

**Explain OLTP vs OLAP as if I were a new engineer.**

**Strong answer:** OLTP systems run the business and OLAP systems analyze it. OLTP handles many small transactions, such as placing an order, so it is normalized, usually row-based, indexed for point lookups, and optimized for low latency and correctness. OLAP handles fewer but heavier queries over history, so it is usually columnar, often denormalized, and optimized for scan throughput. I separate them when analytics starts to affect the application or when I need to combine sources. I then move data with batch or CDC, and I monitor freshness and reconcile totals, because I now have two copies.

**Follow-up: why exactly is columnar faster?** It reads only needed columns, compresses similar values, skips blocks using statistics, and processes values in batches.

**Follow-up: when is columnar worse?** Point lookups of whole rows, and frequent small updates.

**Trap:** saying OLAP is simply "faster" or "for big data". It is faster for one access pattern.

**Our dashboards slow down the production database. What do you do?**

**Strong answer:** First I protect users: find the heavy queries, add timeouts or limits, and move them off peak if possible. Then I confirm the cause from the query plans, memory and I/O, instead of guessing. Short term I might use a read replica, while being honest about lag and about scans still being expensive. Long term I would replicate into an analytical store with batch or CDC, model the data for the dashboards, and define freshness and reconciliation. I would choose the simplest step that meets the freshness the business really needs.

**Follow-up: the business wants real time.** I ask which decision changes with fresher data and what the delay costs. Often a few minutes is enough, and it is far simpler.

**Trap:** jumping straight to Kafka and a new platform.

**Could we use one database for both?**

**Strong answer:** Yes, at small scale, or with an HTAP system when the benefit of one copy outweighs the trade-offs. I would test the real mixed workload, especially whether heavy queries affect transaction latency, and compare operations, cost and lock-in with two simpler systems.

**Trap:** answering yes or no without asking about volume, concurrency and freshness.

## Links

- Row vs Columnar Storage
- What a Data Warehouse Is
- Change Data Capture
