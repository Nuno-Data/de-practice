# One Big Table and Wide Tables

## Summary

One Big Table combines measures and descriptive attributes in a **wide analytical dataset**. It can make common queries simple, but it still needs a declared grain and managed definitions.

## Key Concepts

| Aspect | One Big Table | Star schema |
|---|---|---|
| Joins for users | Few or none | Several |
| Duplication | Higher | Lower |
| Attribute changes | Rebuild or update many rows | Update a dimension or version |
| Reuse | Often purpose-specific | Shared dimensions |
| Best fit | Focused analytics | Broad governed analytics |

- Columnar databases can skip unused columns
- Wide tables are often built from a star rather than replacing it

## Deep Dive

**Why this old idea became popular again**

A single wide table used to be impractical, because row stores read every column. Columnar engines read only the columns a query uses, and compress repeated values very well. So a table with 300 columns costs a 3-column query almost nothing extra. At the same time, dashboards and self-service tools work best without joins. The result is the one big table: facts with their descriptive attributes already attached.

**What you are really buying**

You buy simplicity for the reader, predictable performance and fewer wrong joins. You pay with duplicated logic, slow changes of attributes, and a fixed grain. It is a product made for certain questions. The mistake is to believe it replaces modeling. The modeling still happens. It is only hidden inside the query that builds the table.

**The grain still rules**

Choose one: one row per order line, for example. Every column must then be true at that grain. Customer name is fine, because it has one value per line. The order's shipping fee is not, unless allocated. The number of customer visits is dangerous, because it repeats on each line and someone will sum it. Either leave such columns out or name them so clearly that misuse is unlikely, such as customer_lifetime_visits_do_not_sum. It is ugly, and it works.

**Nested and repeated fields**

Some engines let a row contain an array of structures. An order row can hold its items. You get order-level and item-level data without duplication, and without a join. Order measures stay correct until you unnest. After unnesting, the row means an item, and order measures repeat. It is a powerful compromise, if users understand when the grain changes.

**The cost of change**

When a product is moved to another category, a star changes one dimension row. A wide table must rewrite all rows of that product, perhaps across years of partitions. You can rebuild everything nightly if it is small enough. You can update only recent partitions and treat older values as history. Or you can keep volatile attributes outside and join a small table in a view. Choose per attribute: is the value as of the event, or current? The wide table should say which one in its column names.

**Many tables, many truths**

The first wide table is a success. Then marketing wants one with sessions, and finance wants one with accounting rules. Soon five tables calculate net revenue in five ways. Protect yourself by building all of them from the same conformed facts and dimensions, with metric logic in shared models. The wide tables become interchangeable views of a single truth.

**Feature tables: the same idea for machine learning**

A model needs one row per entity with many features. The special danger is leakage: a feature that contains information from after the prediction moment. If you predict churn on March 1, total orders this year must not include April. So feature tables need an as-of date, and each feature must be computed only from data known by then. Being able to explain point-in-time correctness is a strong signal in interviews.

**Performance details that matter**

Wide does not mean free. Loading must write every column. Schema changes touch a large table. Very wide rows use more memory when you select everything, and SELECT * becomes expensive. Partition by the main time column, cluster by common filters, and check the number of bytes per query. If most queries use the same 20 columns, a narrower table may serve 90 percent of the users at a lower cost.

**Access control gets harder**

In a star, personal data sits in one dimension. In a wide table it is copied next to everything. Column-level security helps where it exists, but every copy must be protected, masked and included in deletion requests. Often the best decision is not to put personal columns in the wide table at all.

**A sensible decision rule**

| Situation | Prefer |
|---|---|
| One team, stable questions, heavy dashboard use | Wide table |
| Many teams and shared metrics | Star, then wide tables from it |
| Attributes change often | Star |
| Event exploration with evolving fields | Wide or nested events |
| Machine learning | Feature table with as-of dates |

**Point-in-time features**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES (1, DATE '2026-01-10', 50), (1, DATE '2026-03-05', 70), (2, DATE '2026-02-01', 20)) AS t(customer_id, day, total);
CREATE TABLE labels AS SELECT * FROM (VALUES (1, DATE '2026-03-01'), (2, DATE '2026-03-01')) AS t(customer_id, as_of);

SELECT l.customer_id, SUM(o.total) AS leaking, COALESCE(SUM(o.total) FILTER (WHERE o.day < l.as_of), 0) AS correct
FROM labels AS l LEFT JOIN orders AS o USING (customer_id) GROUP BY l.customer_id ORDER BY l.customer_id;
```

**Result:** customer 1 has 120 with leakage and 50 correctly. The March 5 order was not known on March 1.

## AWS and GCP

| Choice | AWS | GCP |
|---|---|---|
| Wide warehouse table | Redshift | BigQuery |
| Wide files | Parquet on S3 with Athena | Parquet on Cloud Storage with BigQuery |
| Nested records | Redshift SUPER | BigQuery STRUCT and ARRAY |
| Sparse operational rows | DynamoDB, Keyspaces | Bigtable, Firestore |

## Examples

**SQL: build a wide sales table**

```sql
CREATE TABLE fact_sales (order_id INTEGER, line_number INTEGER, product_id INTEGER, customer_id INTEGER, amount REAL);
CREATE TABLE dim_product (product_id INTEGER PRIMARY KEY, product TEXT, category TEXT);
CREATE TABLE dim_customer (customer_id INTEGER PRIMARY KEY, customer TEXT, city TEXT);
INSERT INTO fact_sales VALUES (10, 1, 1, 7, 40), (10, 2, 2, 7, 10), (11, 1, 1, 8, 20);
INSERT INTO dim_product VALUES (1, 'Book', 'Reading'), (2, 'Pen', 'Office');
INSERT INTO dim_customer VALUES (7, 'Ana', 'Porto'), (8, 'Rui', 'Lisbon');

CREATE TABLE obt_sales AS
SELECT f.order_id, f.line_number, f.amount, p.product, p.category, c.customer, c.city
FROM fact_sales AS f
LEFT JOIN dim_product AS p ON p.product_id = f.product_id
LEFT JOIN dim_customer AS c ON c.customer_id = f.customer_id;

SELECT city, category, SUM(amount) AS sales
FROM obt_sales GROUP BY city, category ORDER BY city, category;
```

**Result:** Lisbon Reading 20, Porto Office 10, Porto Reading 40

**SQL: check that joins did not multiply rows**

```sql
SELECT (SELECT COUNT(*) FROM fact_sales) AS source_rows,
       (SELECT COUNT(*) FROM obt_sales) AS wide_rows,
       (SELECT SUM(amount) FROM fact_sales) AS source_total,
       (SELECT SUM(amount) FROM obt_sales) AS wide_total;
```

**Result:** 3 rows and a total of 70 on both sides

**SQL: make a customer feature table**

```sql
SELECT customer,
       COUNT(DISTINCT order_id) AS orders,
       SUM(amount) AS revenue,
       SUM(CASE WHEN category = 'Reading' THEN amount ELSE 0 END) AS reading_revenue
FROM obt_sales
GROUP BY customer ORDER BY customer;
```

**Result:** Ana has 1 order, 50 revenue and 40 reading revenue. Rui has 1, 20 and 20.

## Common Pitfalls

- Having no declared grain
- Joining several one-to-many sources into one table
- Creating many overlapping wide tables with different metrics
- Exposing sensitive columns for convenience
- Assuming current dimension values also describe the past

## Interview Questions

**1. When would you use One Big Table?**

For a focused analytical workload where simple access outweighs duplication.

**2. Does it remove the need for modeling?**

No. Grain, definitions, history and tests still matter.

**3. How do you avoid double counting?**

Keep one grain, and aggregate other one-to-many data before joining.

## Interview Answers in Depth

**One big table or star schema?**

**Strong answer:** I treat the star as the governed model and wide tables as products built from it. Wide tables are excellent for known, frequent questions and tools that dislike joins. The star handles shared definitions, history and changing attributes better. For one small team I might start with a wide table, but I would still declare its grain and test it.

**Trap:** arguing only about performance. The maintenance of definitions is the bigger issue.

**What are the risks of a wide table?**

**Strong answer:** Mixed grain and double counting, duplicated metric logic, expensive attribute changes, unclear current or historical meaning, and wider exposure of personal data. I mitigate with a declared grain, uniqueness tests, shared upstream models, clear names and restricted columns.

**How would you build a training table for churn prediction?**

**Strong answer:** One row per customer and as-of date. The label is whether they churn in a defined window after that date, and features use only data known before it. I include event and arrival time, so late data does not leak in. I split training and test by time, and I keep the code that builds features shared with serving, to avoid differences.

**Follow-up: what is leakage?** Using information that would not be available at prediction time. It makes offline results look great and production results fail.

**A user sums a customer-level column in an order-line table. Whose fault is it?**

**Strong answer:** Mostly the design's. If a column is easy to misuse, people will. I would remove it, allocate it, or provide it in a customer-grain table, and add documentation and a metric definition.

## Links

- Denormalization
- Semantic Layer and Metrics
