# Sources and Freshness

## Summary

Sources declare data that dbt did not build. They add **lineage, tests and freshness expectations** to raw inputs.

## Key Concepts

| Feature | Purpose |
|---|---|
| source() | Reference a declared source |
| loaded_at_field | Measure arrival age |
| warn_after | Warning threshold |
| error_after | Error threshold |

- Source freshness measures arrival, not whether values are correct
- Use a true loaded timestamp

## AWS and GCP

| Source | AWS | GCP |
|---|---|---|
| Warehouse table | Redshift | BigQuery |
| Managed replication | Zero-ETL, DMS | Datastream |
| Operational alert | CloudWatch | Cloud Monitoring |

## Examples

**Create a local source macro: macros/create_source.sql**

```text
{% macro create_source() %}
  {% do run_query("create schema if not exists raw") %}
  {% do run_query("create or replace table raw.orders as select 1 as id, 50 as total, current_timestamp as loaded_at") %}
{% endmacro %}
```

**Declare it: models/sources.yml**

```text
version: 2
sources:
  - name: shop
    schema: raw
    tables:
      - name: orders
        config:
          loaded_at_field: "cast(loaded_at as timestamp)"
          freshness:
            warn_after: {count: 1, period: day}
            error_after: {count: 2, period: day}
        columns:
          - name: id
            data_tests: [unique, not_null]
```

**Use it: models/stg_orders.sql**

```text
select id as order_id, total from {{ source('shop', 'orders') }}
```

```text
dbt run-operation create_source
dbt source freshness
dbt build
```

```sql
select * from stg_orders;
```

**Result:** order 1 with total 50, and the source is fresh.

## Common Pitfalls

- Hardcoding raw table names
- Using event time as loaded time
- Setting freshness limits without an agreed expectation

## Interview Questions

**1. source or ref?**

source refers to external declared data. ref refers to a dbt resource.

**2. What does freshness prove?**

Recent arrival, not correctness or completeness.

**3. Why test sources?**

To catch problems before building downstream models.

## Links

- Source Systems and Data Contracts
- Freshness, Volume and Completeness Checks
