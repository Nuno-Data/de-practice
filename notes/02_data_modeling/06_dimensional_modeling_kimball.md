# Dimensional Modeling (Kimball)

## Summary

Dimensional modeling organizes analytics into **facts**, which measure business processes, and **dimensions**, which describe them. Its goal is clear business meaning and efficient analysis.

## Key Concepts

**Four design steps**

1. Choose the business process
1. Declare the grain
1. Identify the dimensions
1. Identify the facts
- A **conformed dimension** has the same meaning across business processes
- The **bus matrix** maps processes to shared dimensions
- A date dimension makes calendars and reporting periods consistent

| Process | Date | Customer | Product | Store |
|---|---|---|---|---|
| Sales | Yes | Yes | Yes | Yes |
| Returns | Yes | Yes | Yes | Yes |
| Inventory | Yes | No | Yes | Yes |

## Deep Dive

**The insight: people think in measurements and context**

Listen to a business question: what were sales by region and month for new customers? There is a measurement, sales, and there are words that describe and group it: region, month, new. Dimensional modeling turns that sentence structure into tables. Facts hold measurements of events. Dimensions hold the words. Because the model mirrors how people ask, it is understandable without a guide, and because the pattern is so regular, engines and BI tools can optimize for it.

**Facts come from processes, not from departments**

The unit of design is a business process: placing orders, shipping, returning, paying. A process produces events with a natural grain and measurements. If you design by department, you get a sales mart and a finance mart with two versions of orders. If you design by process, both departments share the order fact and add their own views. This is the most important organizational idea in Kimball, and it is often skipped.

**The four steps and why the order matters**

1. Choose the process, so you know what event you measure
1. Declare the grain, so you know what one row is
1. Identify the dimensions, which must all be single valued at that grain
1. Identify the facts, which must all be true at that grain

Grain comes before dimensions because it acts as a test. If one row is an order line, customer, product, date and promotion each have one value, so they fit. Salesperson does not, if several share an order. Shipping fee does not, because it belongs to the order. Without the grain you would have no basis for rejecting them.

**Why the lowest sensible grain**

Detail can always be summarized, but a summary cannot be split. Teams that start from a report and store daily totals discover next month that someone needs hours or products. Start at the atomic level and add aggregates later for speed. Storage is cheaper than rebuilding history you no longer have.

**Conformed dimensions: the enterprise glue**

If the sales fact and the inventory fact use the same product dimension, with the same keys and categories, you can compare sell-through. If each has its own product list, you cannot, and no tool will fix it. Conformance is mostly agreement between people. A subset or a rolled-up version can also conform, as long as shared attributes have the same names and values: a month dimension conforms with a date dimension.

The **bus matrix** is the plan: rows are processes and columns are dimensions. It shows which dimensions must be conformed first and lets you deliver one row at a time while building toward an integrated whole. It is an excellent thing to draw in a design interview.

**Drilling across facts, correctly**

Never join two facts directly. Query each separately, group both by the same conformed attributes, then join the two results. Joining raw sales to raw returns by product multiplies every sale by every return.

**Dimensions should be wide and wordy**

A dimension is the user interface of your warehouse. Use full names instead of codes, provide hierarchies, and add useful groupings, such as age band, price band or weekday type. Adding twenty descriptive columns to a product dimension with 10,000 rows costs nothing and prevents dozens of CASE expressions in reports.

**Handling the awkward cases**

| Case | Technique |
|---|---|
| Several salespeople per sale | Bridge with weights, or a fact at a different grain |
| Many small flags | Junk dimension |
| Order number | Degenerate dimension on the fact |
| Several dates | Role-playing date dimension |
| Customer arrives later | Placeholder member, then update |
| Unknown value | Explicit unknown and not-applicable rows |

With a bridge, decide whether amounts are allocated by weights that add up to 1, or whether full amounts are shown with overlap. Both are valid answers to different questions, and the second must not be totaled.

**Where Kimball is weaker**

It assumes that you understand the processes and can agree on dimensions. With dozens of changing sources and strong audit requirements, an integration layer in front is useful. And for exploring semi-structured events, a flexible wide table may come first. Dimensional models are usually the presentation layer, not the only layer.

**Is it still relevant with columnar cloud warehouses?**

Yes, for a reason that is not storage. Engines made some joins cheaper and wide tables more practical. But the discipline of grain, conformed definitions and clear facts is what keeps numbers consistent. A wide table without a declared grain has the same problems as ever, only faster.

**Allocate a shared sale with a weighted bridge**

```sql
CREATE TABLE sales AS SELECT 1 AS sale_id, 100 AS amount;
CREATE TABLE bridge AS SELECT * FROM (VALUES (1, 'Ana', 0.6), (1, 'Rui', 0.4)) AS t(sale_id, person, weight);

SELECT SUM(s.amount) AS unweighted, SUM(s.amount * b.weight) AS weighted FROM sales AS s JOIN bridge AS b USING (sale_id);

SELECT b.person, s.amount * b.weight AS credited FROM sales AS s JOIN bridge AS b USING (sale_id) ORDER BY b.person;
```

**Result:** 200 without weights, 100 with them. Ana is credited 60 and Rui 40.

## AWS and GCP

| Layer | AWS | GCP |
|---|---|---|
| Warehouse | Redshift | BigQuery |
| Transformations | Redshift SQL, Glue, dbt | BigQuery SQL, Dataform, dbt |
| BI and metrics | AWS Quick Sight | Looker |

## Examples

**SQL: build and query a small star**

```sql
CREATE TABLE dim_date (date_key INTEGER PRIMARY KEY, full_date TEXT, month TEXT);
CREATE TABLE dim_product (product_key INTEGER PRIMARY KEY, name TEXT, category TEXT);
CREATE TABLE fact_sales (
    date_key INTEGER REFERENCES dim_date (date_key),
    product_key INTEGER REFERENCES dim_product (product_key),
    order_id INTEGER,
    line_number INTEGER,
    quantity INTEGER,
    sales_amount REAL,
    PRIMARY KEY (order_id, line_number)
);
INSERT INTO dim_date VALUES (20260101, '2026-01-01', '2026-01'), (20260201, '2026-02-01', '2026-02');
INSERT INTO dim_product VALUES (1, 'Book', 'Reading'), (2, 'Pen', 'Office');
INSERT INTO fact_sales VALUES
    (20260101, 1, 10, 1, 2, 40), (20260101, 2, 10, 2, 5, 10),
    (20260201, 1, 11, 1, 1, 20);

SELECT d.month, p.category, SUM(f.sales_amount) AS sales
FROM fact_sales AS f
JOIN dim_date AS d ON d.date_key = f.date_key
JOIN dim_product AS p ON p.product_key = f.product_key
GROUP BY d.month, p.category
ORDER BY d.month, p.category;
```

**Result:** January Office 10, January Reading 40, February Reading 20

**SQL: drill across two facts safely**

```sql
CREATE TABLE fact_returns (date_key INTEGER, product_key INTEGER, return_amount REAL);
INSERT INTO fact_returns VALUES (20260101, 1, 5);

WITH sales AS (
    SELECT product_key, SUM(sales_amount) AS sales FROM fact_sales GROUP BY product_key
), returns AS (
    SELECT product_key, SUM(return_amount) AS returned FROM fact_returns GROUP BY product_key
)
SELECT p.name, COALESCE(s.sales, 0) AS sales, COALESCE(r.returned, 0) AS returned
FROM dim_product AS p
LEFT JOIN sales AS s ON s.product_key = p.product_key
LEFT JOIN returns AS r ON r.product_key = p.product_key
ORDER BY p.name;
```

**Result:** Book has 60 sales and 5 returned. Pen has 10 and 0.

## Common Pitfalls

- Choosing dimensions before declaring grain
- Modeling only one report instead of a business process
- Giving the same dimension different meanings
- Joining two fact tables before aggregating them

## Interview Questions

**1. What are Kimball's four steps?**

Process, grain, dimensions and facts.

**2. What is a conformed dimension?**

A shared dimension with consistent keys, attributes and meaning.

**3. How do you compare two facts?**

Aggregate each to a common grain, then join through conformed dimensions.

## Interview Answers in Depth

**Design a model for an online store's sales.**

**Strong answer:** I clarify the questions, then use Kimball's four steps. Process: order placement. Grain: one row per order line. Dimensions: order date, customer, product, promotion, channel and shipping address, with the order number as a degenerate dimension. Facts: quantity, gross amount, discount, net amount, all additive. Order-level shipping fee goes in a separate order-level fact, or is allocated by a documented rule. I track customer region as Type 2 because commissions need history. Returns are another process with their own fact, sharing the same dimensions. I would draw a small bus matrix for what comes next.

**Follow-up: how do you handle cancellations?** It depends on the question. I may add a cancellation fact, or an accumulating snapshot of the order lifecycle. I avoid deleting the original event.

**Trap:** listing tables without stating the grain.

**What is a conformed dimension and why does it matter?**

**Strong answer:** A dimension with the same keys, attributes and meaning across facts. It lets us compare processes and gives the company one definition. Without it, each mart may be right by itself and the company still cannot add numbers up.

**How would you combine sales and marketing spend?**

**Strong answer:** They have different grains, so I do not join the facts. I aggregate each to a shared grain, such as day, channel and country, and join on conformed dimensions. If spend exists only at campaign level, I either report at that level or use an agreed allocation, and I label it as an allocation.

**Star schema or one big table?**

**Strong answer:** I model the star, because it gives conformed definitions, manageable history and reuse. Then I may publish wide tables from it for specific users or tools. That way there is one place to change a definition.

## Links

- Grain and Fact Tables
- Dimension Tables
