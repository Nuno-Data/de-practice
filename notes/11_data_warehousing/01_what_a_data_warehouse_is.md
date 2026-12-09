# What a Data Warehouse Is

## Summary

A data warehouse stores integrated data for **analysis, reporting and history**. It is organized around business questions rather than application transactions.

## Key Concepts

| Trait | Meaning |
|---|---|
| Integrated | Combines sources consistently |
| Historical | Keeps changes over time |
| Subject-oriented | Organized around business areas |
| Managed | Quality, security and ownership |
| Analytical | Optimized for scans and aggregations |

- A warehouse is both a platform and a set of managed models
- A semantic layer can expose approved metrics

## Deep Dive

**The problem it solves**

A company has a shop database, a payment provider, a CRM and a support tool. Each is correct for its own work, and each has a different idea of a customer. Ask "how much did customers who complained spend last year?" and no single system can answer. A warehouse exists because questions cross systems and cross time, while applications do neither. If you explain it from this problem rather than from a product, your answer is stronger.

**Four classic properties, in plain words**

Subject-oriented means tables are about customers and sales, not about application screens. Integrated means one key, one currency rule and one spelling. Time-variant means you can ask what was true in March. Non-volatile means data is loaded and corrected by controlled processes and not edited by users at random. Bill Inmon's definition is old and still asked.

**Why not simply query production?**

First, a large scan competes with customers for memory, disk and locks. Second, row storage reads every column when you need three. Third, production overwrites: last year's address is gone. Fourth, joins across systems are impossible. Fifth, the schema changes when developers need, without warning analysts. A read replica solves only the first reason. This is a common follow-up.

**What integration really involves**

Matching customers between systems is not a join on email. Emails change, are shared by families and contain typing errors. You need rules: exact match on a verified ID, then normalized email, then perhaps name and birth date with a score. Keep a mapping table with source system, source ID, warehouse key, the rule that matched and the date. When somebody asks why two customers were merged, you can answer, and you can undo it.

**History has two clocks**

Business time is when something was true in the world. System time is when your warehouse learned it. A price change valid from 1 March that arrived on 5 March produces different answers to "what was the price on 2 March?" and "what did we report on 2 March?". Auditors ask the second. Keeping both is called bitemporal modeling, and most teams need at least the load timestamp.

**Workload numbers**

A shop with 200,000 orders per day and 3 lines per order creates about 220 million lines per year. At 100 bytes compressed to about 20 bytes, that is roughly 4.4 GB per year. A warehouse query over a year on three of twenty columns may read a few hundred megabytes. The example below calculates it. The lesson: many companies have data that a warehouse scans in seconds, and cost problems come from repetition, not size.

**Warehouse, lake, lakehouse**

A warehouse offers managed tables, SQL, strong security and good concurrency. A lake offers cheap open files of any kind and any engine. A lakehouse adds table formats to the lake, so transactions and schema work on open files. The border is disappearing: warehouses read Iceberg and lakes offer SQL. Decide by who uses the data, which engines need it, and who will operate it.

**Constraints are often only information**

In BigQuery, Redshift and Snowflake, standard tables accept primary keys but do not enforce them. The optimizer may trust them, so a false key can produce a wrong answer. Uniqueness is therefore your test, not the platform's promise. Many candidates from a database background do not know this.

**When you do not need one**

One application, few gigabytes, three analysts: a replica or DuckDB over files may be enough for a year. Say so in an interview. Build the warehouse when sources multiply, history matters, or reports disagree.

**Columns decide what is read**

```python
lines = 200_000 * 3 * 365
stored_gb = lines * 20 / 1e9
three_of_twenty_gb = stored_gb * 3 / 20
print(lines, round(stored_gb, 2), round(three_of_twenty_gb, 2))
```

**Output:** 219000000 4.38 0.66. Lines per year, stored GB, and GB read for three equal-sized columns.

**Two clocks, two answers**

```sql
CREATE OR REPLACE TABLE price_bt AS SELECT * FROM (VALUES
    (10, DATE '2026-01-01', DATE '2026-01-01'),
    (12, DATE '2026-03-01', DATE '2026-03-05')
) AS t(price, valid_from, known_from);
SELECT
    (SELECT ARG_MAX(price, valid_from) FROM price_bt WHERE valid_from <= DATE '2026-03-02') AS true_price,
    (SELECT ARG_MAX(price, valid_from) FROM price_bt
     WHERE valid_from <= DATE '2026-03-02' AND known_from <= DATE '2026-03-02') AS price_we_reported;
```

**Result:** 12 and 10

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Warehouse | Redshift | BigQuery |
| Raw files | S3 | Cloud Storage |
| BI | AWS Quick Sight | Looker |
| Catalog | Glue Data Catalog | Knowledge Catalog |

## Examples

**SQL: combine two sources**

```sql
CREATE TABLE crm_customers AS SELECT * FROM (VALUES (1, 'ANA@EXAMPLE.COM'), (2, 'rui@example.com')) AS t(id, email);
CREATE TABLE web_orders AS SELECT * FROM (VALUES (10, 'ana@example.com', 50), (11, 'rui@example.com', 20)) AS t(order_id, email, total);
SELECT c.id, SUM(o.total) AS revenue
FROM crm_customers AS c JOIN web_orders AS o ON LOWER(c.email) = LOWER(o.email)
GROUP BY c.id ORDER BY c.id;
```

**Result:** customer 1 has 50, and customer 2 has 20.

**SQL: keep history**

```sql
CREATE TABLE prices AS SELECT * FROM (VALUES
    (1, 10, DATE '2025-01-01', DATE '2026-01-01'),
    (1, 12, DATE '2026-01-01', NULL)
) AS t(product_id, price, valid_from, valid_to);
SELECT price FROM prices
WHERE product_id = 1 AND DATE '2025-06-01' >= valid_from
  AND (valid_to IS NULL OR DATE '2025-06-01' < valid_to);
```

**Result:** 10

**SQL: answer a business question**

```sql
CREATE TABLE sales AS SELECT * FROM (VALUES
    (DATE '2025-01-10', 100), (DATE '2026-01-10', 130)
) AS t(day, amount);
SELECT YEAR(day) AS year, SUM(amount) AS revenue,
    SUM(amount) - LAG(SUM(amount)) OVER (ORDER BY YEAR(day)) AS change
FROM sales GROUP BY year ORDER BY year;
```

**Result:** 2026 is 30 higher than 2025.

## Common Pitfalls

- Copying every source table without a business model
- Letting teams define the same metric differently
- Using the warehouse as an application database
- Keeping data without an owner or purpose

## Interview Questions

**1. What is a data warehouse?**

An integrated, historical and managed store for analytics.

**2. Warehouse or operational database?**

A warehouse serves analysis. An operational database serves application transactions.

**3. Why keep history?**

To explain trends and reproduce what was true in the past.

## Interview Answers in Depth

**What is a data warehouse, and why not query the production database?**

**Strong answer:** It is an integrated, historical store modeled for business questions. Production is built for small transactions, stores rows, overwrites history and holds one system's view. Analysis needs scans over few columns, joins between systems and the past. So I copy data, integrate it under shared keys and definitions, and serve it from columnar storage with its own capacity.

**Follow-up: would a read replica be enough?** It protects production from load. It does not integrate, keep history or change the storage layout.

**Trap:** answering only "performance".

**How do you integrate customers from several systems?**

**Strong answer:** I define matching rules from certain to uncertain, store the mapping with rule and date, give the result a warehouse key, and review uncertain matches. Merges must be reversible because a wrong merge affects revenue and privacy.

**Does your warehouse enforce primary keys?**

**Strong answer:** Usually no for standard analytical tables. They are metadata for the optimizer and documentation. I test uniqueness in the pipeline before publishing.

## Links

- OLTP vs OLAP
- Dimensional Modeling (Kimball)
