# Project Structure: Staging, Intermediate, Marts

## Summary

Organize models by responsibility. **Staging cleans sources, intermediate combines logic, and marts serve users.**

## Key Concepts

| Layer | Typical rule |
|---|---|
| Staging | One source entity, clear names and types |
| Intermediate | Reusable joins or calculations |
| Marts | Business grain and definitions |

- A downstream layer should use ref rather than hardcoded names
- Folder settings can control schemas and materialization

## AWS and GCP

| Layer | AWS Redshift | GCP BigQuery |
|---|---|---|
| Staging | Staging schema | Staging dataset |
| Intermediate | Internal schema | Internal dataset |
| Mart | Business schema | Business dataset |

## Examples

**Seed: seeds/raw_orders.csv**

```text
ID,City,Total
1, porto ,50
2,LISBON,20
```

**Staging: models/staging/stg_orders.sql**

```text
select
    cast("ID" as integer) as order_id,
    lower(trim("City")) as city,
    cast("Total" as decimal(10, 2)) as total
from {{ ref('raw_orders') }}
```

**Intermediate: models/intermediate/int_paid_orders.sql**

```text
select * from {{ ref('stg_orders') }} where total > 0
```

**Mart: models/marts/fct_city_revenue.sql**

```text
{{ config(materialized='table') }}

select city, sum(total) as revenue
from {{ ref('int_paid_orders') }}
group by city
```

```text
dbt build
```

```sql
select * from fct_city_revenue order by city;
```

**Result:** lisbon 20.00, porto 50.00

## Common Pitfalls

- Joining everything in staging
- Building a layer with no responsibility
- Letting a mart read source tables directly

## Interview Questions

**1. What belongs in staging?**

Source-level naming, typing and light cleaning.

**2. Why use intermediate models?**

To name and reuse complex logic.

**3. What should a mart define?**

A business grain, measures, dimensions and owner.

## Links

- Warehouse Architecture and Layers
- Dimensional Modeling (Kimball)
