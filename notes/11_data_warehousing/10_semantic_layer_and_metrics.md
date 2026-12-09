# Semantic Layer and Metrics

## Summary

A semantic layer defines **business entities, relationships and metrics once** for consistent use. A metric needs a formula, grain, filters, time rule and owner.

## Key Concepts

| Element | Example |
|---|---|
| Entity | Customer |
| Dimension | Region |
| Measure | Order amount |
| Metric | Net revenue |
| Time dimension | Order date |
| Filter | Exclude cancelled orders |

- Additive metrics can be summed, while ratios need their parts
- Define how late changes affect historical metrics
- Semantic access must respect data security

## Deep Dive

**Why metrics differ**

"Active customers" may mean logged in or bought, include cancelled ones or not, cover 28 days or a month, in Lisbon time or UTC, including test users or not. Five decisions with two options are already 32 possible numbers. Teams that write SQL separately will choose differently, and every one is defensible. The semantic layer does not make them agree, people do. It makes the agreement executable.

**What a full definition contains**

Name, business meaning, formula, source and grain, allowed dimensions, filters, time column and time zone, unit and currency, behavior for nulls, late data policy, owner, and changes with dates. If one is missing, somebody will choose it for you. Test yourself with net revenue: are shipping and tax included, at which exchange rate, and does a refund reduce the month of the sale or of the refund?

**Types of metrics**

Simple: a sum or count. Ratio: numerator over denominator, calculated after aggregation. Cumulative: running total or last 30 days. Derived: a formula of other metrics. Conversion: people who did A then B in a window. Each has its own trap. Cumulative distinct users need the set and not sums.

**Additive, semi-additive, non-additive**

Amount is additive over everything. An account balance is additive over accounts and not over time: use the last or the average day. A ratio is not additive at all. A semantic layer should know this, so nobody gets the sum of 30 daily balances. Interviewers like the balance example.

**Average of averages**

Store A has 10 visits and 1 order, store B 1,000 visits and 300 orders. The average of 10 and 30 percent is 20 percent. The true rate is 301 of 1,010, about 29.8 percent. Store the parts and divide last. In addition Simpson's paradox may occur: every segment improves and the total falls because the mix changed. The example shows it.

**Where it can live**

In BI (Looker, Power BI), rich but tied to the tool. In the transformation layer (dbt Semantic Layer with MetricFlow), versioned in code and open to several tools. In the warehouse itself (views, semantic views in Snowflake, metric views in Databricks). As a separate service. A table of tested marts with daily grain is the simplest semantic layer, and often enough.

**How a request becomes SQL**

The user asks for revenue by month and region. The layer finds the fact, the correct time column, the join path, adds filters, aggregates each fact at its own grain, and joins results. It must avoid fan-out, so relations need correct one-to-many declarations. A wrong declared relation gives silent double counting.

**Changing a metric**

Treat it as an API. Publish revenue_v2 beside v1, show both, announce a date, explain the difference, migrate, remove. Never change history silently: finance will compare last year's printed report.

**AI and natural language**

A language model that writes SQL against raw tables may invent joins and definitions. Against a governed semantic layer it chooses among approved metrics, which leaves less to guess. It must still obey row security. This is a modern argument for the old idea.

**Tests**

Compare with a trusted total, for example the accounting system, with tolerance and reason. Check that the sum over all regions equals the total, including unknown region. Check that the same number comes through the dashboard and API.

**Rates and the changing mix**

```sql
CREATE OR REPLACE TABLE rates AS SELECT * FROM (VALUES
    ('2025', 'web', 900, 90), ('2025', 'store', 100, 50),
    ('2026', 'web', 1800, 198), ('2026', 'store', 100, 55)
) AS t(yr, channel, visits, orders);
SELECT channel, ROUND(MAX(CASE WHEN yr = '2025' THEN orders / visits END), 3) AS y2025,
    ROUND(MAX(CASE WHEN yr = '2026' THEN orders / visits END), 3) AS y2026
FROM rates GROUP BY channel ORDER BY channel;
SELECT yr, ROUND(SUM(orders) / SUM(visits), 3) AS total_rate FROM rates GROUP BY yr ORDER BY yr;
```

**Result:** store rises from 0.5 to 0.55 and web from 0.1 to 0.11, while the total falls from 0.14 to 0.133.

**A balance is semi-additive**

```sql
CREATE OR REPLACE TABLE balances AS SELECT * FROM (VALUES
    (1, DATE '2026-01-30', 100), (1, DATE '2026-01-31', 120),
    (2, DATE '2026-01-30', 50), (2, DATE '2026-01-31', 50)
) AS t(account, day, balance);
SELECT SUM(balance) AS wrong FROM balances;
SELECT SUM(balance) AS month_end FROM balances WHERE day = (SELECT MAX(day) FROM balances);
```

**Result:** 320 is wrong, and 170 is the month-end balance.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| BI semantic model | AWS Quick Sight datasets | Looker LookML |
| Transformation metrics | dbt semantic layer | dbt semantic layer |
| Catalog meaning | Glue Data Catalog and governance tools | Knowledge Catalog |

## Examples

**SQL: define net revenue once**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES
    (1, 'paid', 100, 10), (2, 'cancelled', 50, 0), (3, 'paid', 40, 5)
) AS t(id, status, gross, refund);
CREATE VIEW metric_orders AS
SELECT *, CASE WHEN status = 'paid' THEN gross - refund ELSE 0 END AS net_revenue FROM orders;
SELECT SUM(net_revenue) FROM metric_orders;
```

**Result:** 125

**SQL: calculate a ratio correctly**

```sql
CREATE TABLE traffic AS SELECT * FROM (VALUES ('A', 1, 10), ('B', 90, 100)) AS t(channel, orders, visits);
SELECT AVG(orders / visits) AS average_rate, SUM(orders) / SUM(visits) AS total_rate FROM traffic;
```

**Result:** the simple average is 0.5, while the total rate is about 0.827.

**SQL: avoid double counting across grains**

```sql
CREATE TABLE lines AS SELECT * FROM (VALUES (1, 1, 60), (1, 2, 40)) AS t(order_id, line_id, amount);
CREATE TABLE fees AS SELECT * FROM (VALUES (1, 5)) AS t(order_id, fee);
SELECT SUM(amount) AS sales, (SELECT SUM(fee) FROM fees) AS fees FROM lines;
```

**Result:** 100 sales and 5 fees. Joining fees to lines first would repeat the fee.

**Python: test a metric against its contract**

```python
metric = {"name": "net_revenue", "grain": "order", "owner": "finance", "unit": "EUR", "filter": "paid"}
required = {"name", "grain", "owner", "unit", "filter"}
print(required <= metric.keys())
```

**Output:** True

## Common Pitfalls

- Defining revenue in every dashboard
- Averaging ratios
- Mixing grains
- Publishing metrics without owners

## Interview Questions

**1. What is a semantic layer?**

A shared, governed representation of business entities and metrics.

**2. What defines a metric?**

Formula, grain, dimensions, filters, time, unit and owner.

**3. How do you calculate an overall ratio?**

Divide the total numerator by the total denominator.

## Interview Answers in Depth

**What is a semantic layer and why have one?**

**Strong answer:** It holds entities, relations and metric definitions once, and turns requests into correct SQL for every tool. It prevents different answers for one question, avoids fan-out and average-of-average errors, and carries security and ownership. The technology is easier than the agreement, so I start with the ten most disputed metrics.

**Follow-up: do small teams need a product?** Tested marts and documented views may be enough.

**How do you change a published metric?**

**Strong answer:** A new version beside the old, with a comparison and reasons, a notice and date, migration of consumers found by lineage, then removal. Historical restatement is an explicit decision by the owner.

**Trap:** editing the formula on a quiet Friday.

**Conversion improved in every channel but fell overall. Is this possible?**

**Strong answer:** Yes, the mix moved to a channel with a lower rate. I show rates and weights, calculate the effect of mix and of rate separately, and never average the rates.

## Links

- Grain and Fact Tables
- Data Quality Dimensions
