# Warehouse Architecture and Layers

## Summary

Layers separate **source preservation, cleaning, integration and business use**. Each should have a clear contract and owner.

## Key Concepts

| Layer | Purpose | Typical users |
|---|---|---|
| Landing or raw | Preserve source input | Engineers |
| Staging | Types, names and deduplication | Engineers |
| Integration | Shared business entities | Engineers |
| Marts | Business-ready models | Analysts |
| Semantic | Approved metrics | BI users and applications |

- More layers are useful only when they reduce risk or duplication
- Raw does not mean unsecured
- Control access at each layer

## AWS and GCP

| Layer | AWS | GCP |
|---|---|---|
| Raw | S3 or Redshift | Cloud Storage or BigQuery |
| Transform | Redshift SQL, Glue, dbt | BigQuery SQL, Dataform, dbt |
| Mart | Redshift schemas | BigQuery datasets |
| Semantic | BI tool or dbt semantic layer | Looker or dbt semantic layer |

## Examples

**SQL: build layers**

```sql
CREATE SCHEMA raw;
CREATE SCHEMA staging;
CREATE SCHEMA marts;
CREATE TABLE raw.orders AS SELECT * FROM (VALUES
    ('1', ' Porto ', '50', 1), ('1', 'Porto', '55', 2), ('2', 'LISBON', '20', 1)
) AS t(id, city, total, version);
CREATE VIEW staging.orders AS
SELECT CAST(id AS INTEGER) AS id, LOWER(TRIM(city)) AS city, CAST(total AS DECIMAL(10, 2)) AS total
FROM raw.orders
QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1;
CREATE TABLE marts.city_sales AS
SELECT city, SUM(total) AS revenue FROM staging.orders GROUP BY city;
SELECT * FROM marts.city_sales ORDER BY city;
```

**Result:** lisbon 20.00, porto 55.00

**SQL: trace counts through layers**

```sql
SELECT (SELECT COUNT(*) FROM raw.orders) AS raw_rows,
       (SELECT COUNT(*) FROM staging.orders) AS staging_rows,
       (SELECT COUNT(*) FROM marts.city_sales) AS mart_rows;
```

**Result:** 3, 2, 2. The change from 3 to 2 is the removed older version.

**SQL: reconcile the total**

```sql
SELECT (SELECT SUM(total) FROM staging.orders) = (SELECT SUM(revenue) FROM marts.city_sales) AS balanced;
```

**Result:** true

## Common Pitfalls

- Adding layers with no responsibility
- Letting dashboards query raw tables
- Hiding business rules in several layers
- Having no reconciliation between layers

## Interview Questions

**1. Why use layers?**

To separate responsibilities, preserve input and make changes testable.

**2. Where do business rules belong?**

In shared integration or mart models, not repeated in dashboards.

**3. What is a semantic layer?**

A governed definition of business metrics and relationships.

## Links

- Zones and Medallion Architecture
- Project Structure: Staging, Intermediate, Marts
