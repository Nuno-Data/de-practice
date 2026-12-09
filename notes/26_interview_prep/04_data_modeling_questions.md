# Data Modeling Questions

## Overview

Modeling questions check whether you can turn a business process into tables that are **correct, easy to query and able to keep history**. Expect a business case ("model an e-commerce store", "model ride sharing"), questions on **grain**, facts and dimensions, **slowly changing dimensions**, keys, normalization versus denormalization, and modern choices such as wide tables in a lakehouse. The key skill is asking about the business questions first, then declaring the grain.

| Concept | One-sentence answer |
|---|---|
| Grain | What one row of a fact table represents; declare it before choosing columns |
| Fact table | Measurements of a business event, with foreign keys to dimensions |
| Dimension | Descriptive context used to filter and group (customer, product, date) |
| Star schema | Facts joined directly to denormalized dimensions |
| Snowflake schema | Dimensions normalized into several tables |
| SCD type 1 | Overwrite: no history |
| SCD type 2 | New row per change with valid_from, valid_to and is_current |
| Surrogate key | Warehouse-generated key, independent of source keys and needed for SCD 2 |
| Fact types | Transaction, periodic snapshot, accumulating snapshot, factless |
| Normalization | Remove redundancy for safe writes (OLTP); denormalize for reads (analytics) |

**A five-step answer to "model X"**

- Ask which business process and which questions: revenue by product, delivery times, retention
- Declare the grain: one row per order line, per ride, per daily account balance
- Choose dimensions: who, what, where, when, how
- Choose facts (measures) and say which are additive, semi-additive or non-additive
- Discuss history (SCD), late data, and how the model is loaded and tested

## Questions

1. Model an e-commerce store for revenue and product analytics.
1. What is the grain, and why declare it first?
1. How do you implement SCD type 2, and how do facts join to the right version?
1. Star or snowflake schema: which and why?
1. What are additive, semi-additive and non-additive measures?
1. When would you use one big wide table instead of a star schema?
1. How do you handle a many-to-many relationship such as orders and promotions?

## Answers

**1. Model an e-commerce store.**

**Strong answer:** First ask the questions: revenue by product, category, customer segment and country over time; returns; marketing attribution. Grain of the main fact: one row per order line. fact_order_line has date_key, customer_key, product_key, store or channel key, promotion key, quantity, unit price, discount and net amount. Dimensions: dim_customer (SCD 2 for segment and country), dim_product (SCD 2 for category and price list), dim_date, dim_channel. Separate facts for returns (one row per returned line), payments and a daily inventory snapshot. Then mention loading (incremental by order date with a lookback for late updates), tests (unique and not-null keys, relationships) and a semantic layer for metrics.

**Follow-up: where does order-level shipping cost go?** It is at a coarser grain than order lines: either a separate fact_order at order grain, or allocate it to lines with a documented rule.

**2. Why declare the grain first?**

**Strong answer:** Every column must be true at that grain. Mixing grains (order lines and order totals in one table) leads to double counting when people sum.

```sql
CREATE TABLE mixed AS SELECT * FROM (VALUES (1, 'pen', 2.0, 10.0), (1, 'ink', 8.0, 10.0), (2, 'pad', 5.0, 5.0)) AS t(order_id, product, line_amount, order_shipping);
SELECT sum(line_amount) AS revenue, sum(order_shipping) AS wrong_shipping, (SELECT sum(s) FROM (SELECT DISTINCT order_id, order_shipping AS s FROM mixed)) AS right_shipping FROM mixed;
```

**Result:** (15.0, 25.0, 15.0). Order-level shipping repeated on each line is summed twice for order 1.

**3. SCD type 2 and joining facts.**

**Strong answer:** When a tracked attribute changes, close the current row (valid_to = change time, is_current = false) and insert a new row with a new surrogate key. Facts store the surrogate key that was current at the event time, found by a range join on the natural key and valid_from to valid_to.

```sql
CREATE TABLE dim_customer AS SELECT * FROM (VALUES (101, 7, 'Basic', TIMESTAMP '2026-01-01', TIMESTAMP '2026-06-01'), (102, 7, 'Gold', TIMESTAMP '2026-06-01', TIMESTAMP '9999-12-31')) AS t(customer_key, customer_id, tier, valid_from, valid_to);
CREATE TABLE raw_orders AS SELECT * FROM (VALUES (1, 7, TIMESTAMP '2026-03-10', 50.0), (2, 7, TIMESTAMP '2026-07-02', 80.0)) AS t(order_id, customer_id, ordered_at, amount);
SELECT o.order_id, d.customer_key, d.tier FROM raw_orders o JOIN dim_customer d ON o.customer_id = d.customer_id AND o.ordered_at >= d.valid_from AND o.ordered_at < d.valid_to ORDER BY o.order_id;
```

**Result:** (1, 101, Basic), (2, 102, Gold). Revenue by tier stays historically correct: the March order counts as Basic even after the upgrade.

**Trap:** using BETWEEN with inclusive ends, which matches two versions at the exact change time.

**4. Star or snowflake?**

**Strong answer:** Star by default for analytics: fewer joins, simpler for BI tools, and storage is cheap. Snowflake when a dimension is huge and has a large shared sub-dimension, or when the tool or governance needs it. Columnar warehouses make the redundancy of a star schema cheap.

**5. Additive, semi-additive, non-additive.**

**Strong answer:** Additive measures can be summed over every dimension (revenue). Semi-additive cannot be summed over time (account balance, inventory level: use the last value or the average). Non-additive cannot be summed at all (ratios, percentages, distinct counts): store the numerator and denominator and compute the ratio at query time.

**6. One big table?**

**Strong answer:** A wide denormalized table is good for a well-known, heavily used use case (a dashboard or ML features) on columnar storage. It is harder to maintain when dimensions change and history matters, so build it from a star schema rather than instead of one.

**7. Many-to-many relationships.**

**Strong answer:** Use a bridge table (order_promotion with order key, promotion key and an allocation weight) so revenue can be split without double counting.

## Mistakes to Avoid

- Starting with tables before asking about business questions
- Not declaring the grain, or mixing grains in one fact
- Using natural keys in facts when dimensions need history
- Storing ratios instead of their parts
- Forgetting late-arriving facts and dimensions (unknown member rows)

## Practice Log

| Date | Case | Grain chosen | Feedback | Next step |
|---|---|---|---|---|
| example | Ride sharing | One row per completed ride | Forgot cancellations | Add a fact for ride requests |

## Links

- Grain and Fact Tables
- Slowly Changing Dimensions
- Dimensional Modeling (Kimball)
