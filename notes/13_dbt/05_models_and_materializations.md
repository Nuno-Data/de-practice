# Models and Materializations

## Summary

A materialization controls **how a model's SQL becomes a database object**. Choose from freshness, build cost, query cost and maintenance.

## Key Concepts

| Materialization | Result | Good for |
|---|---|---|
| View | Stored query | Light staging |
| Table | Stored rows | Expensive or frequent reads |
| Incremental | Updated table | Large changing data |
| Ephemeral | Inlined query | Small reusable logic |

- A table is rebuilt unless another strategy is selected
- Ephemeral models do not create queryable relations

## AWS and GCP

| Materialization | AWS Redshift | GCP BigQuery |
|---|---|---|
| View and table | Supported | Supported |
| Incremental | Supported strategies vary | Supported strategies vary |
| Materialized view | Adapter support | Adapter support |

## Examples

**View: models/view_model.sql**

```text
{{ config(materialized='view') }}

select 1 as id, 20 as amount
```

**Ephemeral: models/ephemeral_model.sql**

```text
{{ config(materialized='ephemeral') }}

select id, amount * 2 as doubled from {{ ref('view_model') }}
```

**Table: models/table_model.sql**

```text
{{ config(materialized='table') }}

select * from {{ ref('ephemeral_model') }}
```

```text
dbt build
```

```sql
select table_name, table_type from information_schema.tables order by table_name;
select * from table_model;
```

**Result:** table_model is a table and view_model is a view. There is no ephemeral object. The value is 40.

## Common Pitfalls

- Materializing every model as a table
- Using long chains of ephemeral models
- Choosing incremental before proving the need

## Interview Questions

**1. View or table?**

A view computes when queried. A table stores results.

**2. What is ephemeral?**

SQL inlined into models that reference it.

**3. When use incremental?**

When rebuilding is too expensive and changes are reliable.

## Links

- Materialized Views and Caching
- Incremental Models
