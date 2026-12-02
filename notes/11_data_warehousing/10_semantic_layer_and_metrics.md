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

## Links

- Grain and Fact Tables
- Data Quality Dimensions
