# Data Marts

## Summary

A data mart is a focused set of business-ready data for **one process or audience**. Good marts share definitions rather than becoming isolated copies.

## Key Concepts

| Type | Source |
|---|---|
| Dependent | Integrated warehouse |
| Independent | Directly from sources |
| Hybrid | Both |

- Conformed dimensions connect marts
- Declare grain, freshness, owner and access
- A mart may be a schema, dataset, tables or views

## Deep Dive

**Why marts exist at all**

A warehouse may have hundreds of tables. A finance analyst needs eight of them, with names they recognize, at the correct grain and with access they are allowed. A mart reduces choice. That reduction is the product. When an analyst must ask an engineer which of four order tables is right, there is no mart, only tables.

**Dependent or independent**

A dependent mart is built from integrated data. An independent one reads sources directly, which is fast for the first team and expensive for the fifth: every team repeats extraction and cleaning, and revenue differs between departments. If you inherit independent marts, do not rewrite all at once. Choose the shared dimensions, conform them, and move one mart at a time while comparing numbers.

**Conformed dimensions are the glue**

Sales, returns and inventory can be compared per product only when all use the same product key and the same category rules. Conformed does not mean identical tables. A monthly forecast may use a smaller dimension at category level, which must be a correct subset of the full one. The bus matrix is the plan: processes as rows, dimensions as columns, crosses where they meet.

**Drill across, never join facts directly**

To compare sales and returns, aggregate each to the shared grain, then join the results. Joining two facts row to row multiplies rows: 3 sales and 2 returns of one product become 6 rows, and both totals are wrong. The example below shows the number. This is one of the most frequent practical errors in BI and a favorite interview question.

**Wide table or star?**

A wide table, one row per order line with all attributes, is simple and quick in columnar engines. It repeats attributes, has one grain only, and an attribute change means rewriting. A star keeps dimensions reusable and history controlled. Good practice: keep the star as the truth, and publish wide tables from it for tools or people that need them. The wide table is an output, not a second model.

**Grain is a sentence**

Write it: one row per order line per day of shipment. If you cannot write it, nobody can sum it safely. Two grains in one table, such as daily rows plus a monthly total row, guarantee that somebody will count twice.

**A mart is a product**

It has an owner, a purpose, documented columns, freshness, tests, access rules, a version policy and a date of review. Record who uses it. With query history you can find marts without a reader in 90 days and retire them: announce, block access for two weeks, then remove. Blocking first is reversible and finds hidden users. Check for yearly uses, such as an audit, before removing.

**Security design**

Give access to a mart by group rather than by person. Use row rules when a manager may see only one region, and column rules for salary or contact data. Remember that aggregates can reveal individuals: an average salary of a group with one person is a salary. Set a minimum group size.

**How many?**

By business process, not by report or department. If marketing and finance both need sales, that is one sales mart with two views, not two marts with two definitions. A warehouse with 12 understood marts beats one with 150.

**Data products and mesh**

Data mesh gives business domains ownership of their data products, on a shared platform with common rules. It solves a central team that became a bottleneck. It does not remove the need for conformed keys, and small companies rarely need it. If asked, say which organizational problem it solves before describing it.

**Why facts are not joined directly**

```sql
CREATE OR REPLACE TABLE s AS SELECT * FROM (VALUES (1, 10), (1, 10), (1, 10)) AS t(product, amount);
CREATE OR REPLACE TABLE r AS SELECT * FROM (VALUES (1, 4), (1, 4)) AS t(product, amount);
SELECT SUM(s.amount) AS sales, SUM(r.amount) AS returns FROM s JOIN r USING (product);
SELECT a.sales, b.returns
FROM (SELECT product, SUM(amount) AS sales FROM s GROUP BY product) AS a
JOIN (SELECT product, SUM(amount) AS returns FROM r GROUP BY product) AS b USING (product);
```

**Result:** 60 and 24 are wrong. 30 and 8 are correct.

**Find marts without readers**

```python
from datetime import date

last_read = {"sales": date(2026, 3, 1), "old_campaign": date(2025, 9, 1), "stock": date(2026, 2, 20)}
today = date(2026, 3, 2)
print([m for m, d in last_read.items() if (today - d).days > 90])
```

**Output:** ['old_campaign']

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Organize | Redshift schemas and databases | BigQuery datasets and projects |
| Share | Redshift data sharing | BigQuery sharing |
| Restrict | Roles and row-level security | IAM, row and column policies |

## Examples

**SQL: sales and returns with a shared dimension**

```sql
CREATE TABLE dim_product AS SELECT * FROM (VALUES (1, 'Book'), (2, 'Pen')) AS t(product_key, product);
CREATE TABLE fact_sales AS SELECT * FROM (VALUES (1, 100), (1, 50), (2, 20)) AS t(product_key, amount);
CREATE TABLE fact_returns AS SELECT * FROM (VALUES (1, 15)) AS t(product_key, amount);
WITH s AS (SELECT product_key, SUM(amount) AS sales FROM fact_sales GROUP BY product_key),
     r AS (SELECT product_key, SUM(amount) AS returned FROM fact_returns GROUP BY product_key)
SELECT p.product, COALESCE(s.sales, 0) AS sales, COALESCE(r.returned, 0) AS returned
FROM dim_product AS p LEFT JOIN s USING (product_key) LEFT JOIN r USING (product_key)
ORDER BY p.product;
```

**Result:** Book 150 and 15, Pen 20 and 0

**SQL: expose a focused view**

```sql
CREATE SCHEMA finance;
CREATE VIEW finance.product_revenue AS
SELECT product, SUM(amount) AS revenue FROM fact_sales JOIN dim_product USING (product_key) GROUP BY product;
SELECT * FROM finance.product_revenue ORDER BY product;
```

**Result:** Book 150, Pen 20

**SQL: detect a nonconformed value**

```sql
CREATE TABLE marketing_products AS SELECT * FROM (VALUES ('Books'), ('Pen')) AS t(product);
SELECT product FROM marketing_products EXCEPT SELECT product FROM dim_product;
```

**Result:** Books

## Common Pitfalls

- Creating a mart for every report
- Redefining shared dimensions
- Copying sensitive data without need
- Leaving old marts with no owner

## Interview Questions

**1. Warehouse or mart?**

A warehouse serves broad integrated needs. A mart focuses on a process or audience.

**2. Why use conformed dimensions?**

To compare processes consistently.

**3. What should a mart document?**

Grain, meaning, freshness, quality, owner and access.

## Interview Answers in Depth

**Marketing and finance report different revenue. What do you do?**

**Strong answer:** I take one day and compare the rows, not only the totals. Usually the difference is status filters, tax, refund date, time zone or currency. I write both definitions, bring owners together, and name them: gross ordered revenue and net recognized revenue. Both are built from one fact with shared logic. Two names for two numbers is fine. One name for two numbers is not.

**How do you compare two business processes?**

**Strong answer:** Drill across. I aggregate each fact to a common grain of conformed dimensions and join the aggregates, with a full outer join if one side may be missing.

**Trap:** joining two fact tables on a shared key.

**When would you give people a wide table?**

**Strong answer:** For a stable, popular question at one grain, or a tool that handles joins badly. I generate it from the star, test that totals agree, and treat it as disposable.

**Follow-up: how does history work in it?** Attributes are frozen as of the event if joined by the versioned key, or current if rebuilt from the current dimension. I document which.

## Links

- Dimension Tables
- Inmon vs Kimball
