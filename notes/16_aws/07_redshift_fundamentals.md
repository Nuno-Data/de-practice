# Redshift Fundamentals

## Summary

Redshift is an AWS analytical warehouse. Learn **loading, distribution, sorting, schemas, permissions and workload behavior**.

## Key Concepts

| Feature | Purpose |
|---|---|
| Provisioned cluster | Managed warehouse capacity |
| Serverless | Warehouse without managing clusters |
| COPY | Bulk load |
| SUPER | Semi-structured data |
| Data sharing | Share live data |
| Spectrum | Query files in S3 |

- Primary and foreign keys are informational, so test integrity
- Redshift supports QUALIFY, MERGE and ROLLUP

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Warehouse | Redshift | BigQuery |
| File queries | Spectrum, Athena | External tables |
| Semi-structured | SUPER | JSON, STRUCT, ARRAY |

## Examples

**SQL: aggregate in DuckDB**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 'Porto', 50), (2, 'Porto', 30), (3, 'Lisbon', 20)) AS t(id, city, total);
SELECT city, SUM(total) FROM orders GROUP BY city ORDER BY city;
```

**Result:** Lisbon 20, Porto 80

**SQL: test an informational key**

```sql
CREATE TABLE staged AS SELECT * FROM (VALUES (1), (1), (2)) AS t(id);
SELECT id, COUNT(*) FROM staged GROUP BY id HAVING COUNT(*) > 1;
```

**Result:** ID 1 appears twice.

**SQL: keep the latest row**

```sql
CREATE TABLE changes AS SELECT * FROM (VALUES (1, 'Porto', 1), (1, 'Lisbon', 2)) AS t(id, city, version);
SELECT id, city FROM changes QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1;
```

**Result:** 1 Lisbon

**Redshift: COPY Parquet**

```text
COPY staging.orders
FROM 's3://example-data/orders/'
IAM_ROLE 'arn:aws:iam::123456789012:role/RedshiftLoad'
FORMAT AS PARQUET;
```

## Common Pitfalls

- Assuming declared keys are enforced
- Loading rows one at a time
- Ignoring distribution and sort behavior

## Interview Questions

**1. Serverless or provisioned?**

Compare workload patterns, controls, capacity and operations.

**2. What does COPY do?**

Loads data in parallel from supported sources.

**3. Are Redshift keys enforced?**

Primary and foreign keys are informational.

## Links

- Loading Strategies
- BigQuery Fundamentals
