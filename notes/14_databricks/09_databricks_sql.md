# Databricks SQL

## Summary

Databricks SQL provides SQL warehouses, queries, dashboards and BI access over governed data. Design **stable models and limits** before adding dashboards.

## Key Concepts

| Item | Purpose |
|---|---|
| SQL warehouse | Query compute |
| Saved query | Reusable SQL |
| Dashboard | Present results |
| Alert | Notify on a condition |
| Materialized view | Maintained result |

- Control warehouse size, scaling and stop time
- Free Edition has one 2X-Small SQL warehouse

## AWS and GCP

| Alternative | AWS | GCP |
|---|---|---|
| Warehouse SQL | Redshift | BigQuery |
| Serverless lake SQL | Athena | BigQuery |
| BI | AWS Quick Sight | Looker |

## Examples

**SQL: business metric in DuckDB**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES
    (DATE '2026-01-01', 'paid', 50), (DATE '2026-01-01', 'cancelled', 20), (DATE '2026-01-02', 'paid', 70)
) AS t(day, status, total);
CREATE VIEW daily_revenue AS SELECT day, SUM(CASE WHEN status = 'paid' THEN total ELSE 0 END) AS revenue FROM orders GROUP BY day;
SELECT revenue FROM daily_revenue ORDER BY day;
```

**Result:** 50, then 70

**SQL: top row per group**

```sql
CREATE TABLE sales AS SELECT * FROM (VALUES ('Porto', 'Book', 50), ('Porto', 'Pen', 20), ('Lisbon', 'Book', 30)) AS t(city, product, amount);
SELECT city, product FROM sales
QUALIFY ROW_NUMBER() OVER (PARTITION BY city ORDER BY amount DESC, product) = 1
ORDER BY city;
```

**Result:** Book for Lisbon and Porto

**SQL: alert condition**

```sql
SELECT COUNT(*) AS invalid_days FROM daily_revenue WHERE revenue < 0;
```

**Result:** 0. An alert could trigger when this exceeds zero.

**Databricks SQL: read files for exploration**

```text
SELECT * FROM read_files('/Volumes/main/raw/orders/', format => 'json') LIMIT 20;
```

## Common Pitfalls

- Building dashboards on raw tables
- Leaving warehouses running
- Giving every dashboard a different metric definition

## Interview Questions

**1. What is a SQL warehouse?**

Compute for SQL analytics.

**2. How do you control cost?**

Choose size, scaling, stop time, query limits and efficient tables.

**3. Where should metrics be defined?**

In shared governed models or a semantic layer.

## Links

- Semantic Layer and Metrics
- Window Functions
