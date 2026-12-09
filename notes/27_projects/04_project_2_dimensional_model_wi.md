# Project 2: Dimensional Model with dbt

## Goal

Turn raw e-commerce data into a **tested star schema with dbt**: staging models that clean sources, a customer dimension with history, an order fact at a clear grain, and a mart that answers business questions. The project shows modeling judgment, SQL quality, testing and documentation, which are the core of analytics engineering and of many data engineering roles.

**Business questions**

- Daily revenue by customer country
- Number of active customers per month
- Average order value for new versus returning customers

## Architecture

| Layer | Models | Purpose |
|---|---|---|
| Sources and seeds | raw_orders, raw_customers | Raw data as delivered |
| Staging | stg_orders, stg_customers | Rename, cast, clean, one model per source table |
| Marts: dimensions | dim_customers | One row per customer with attributes (SCD 2 via snapshots in a full version) |
| Marts: facts | fct_orders | One row per order, only valid orders, keys to dimensions |
| Marts: reporting | rpt_daily_revenue | Aggregates for dashboards |
| Tests | unique, not_null, relationships, accepted_values, custom | Block bad data before it reaches users |

## Tech Stack

| Part | Local | AWS | GCP |
|---|---|---|---|
| Warehouse | DuckDB with dbt-duckdb | Redshift with dbt-redshift, or Athena | BigQuery with dbt-bigquery |
| Raw data loading | dbt seeds or Python | S3 plus COPY | Cloud Storage plus load jobs |
| Orchestration | dbt build in a cron or Airflow | MWAA | Managed Airflow |
| CI | GitHub Actions running dbt build on a CI target | CodeBuild | Cloud Build |
| Docs | dbt docs generate | Hosted static site | Hosted static site |

## Steps

1. Load raw data as seeds (small) or sources (real tables) and declare sources with freshness.
1. Write one staging model per source with renames, casts and simple cleaning.
1. Declare the grain of each mart and build dimensions and facts.
1. Add generic tests to every key and custom tests for business rules.
1. Build a reporting model and check numbers by hand for one day.
1. Add CI that runs dbt build on every pull request, and generate docs.

**Seed: seeds/raw_customers.csv**

```text
id,name,country,created_at
1,Ana,PT,2026-10-01
2,Ben,DE,2026-11-15
3,Cy,PT,2026-12-01
```

**Seed: seeds/raw_orders.csv**

```text
id,customer_id,ordered_at,status,amount
10,1,2026-12-01,paid,120.50
11,2,2026-12-01,paid,80.00
12,1,2026-12-02,cancelled,40.00
13,3,2026-12-02,PAID,60.00
```

**Model: models/staging/stg_orders.sql**

```text
select
    id as order_id,
    customer_id,
    cast(ordered_at as date) as order_date,
    lower(status) as status,
    cast(amount as decimal(12, 2)) as amount
from {{ ref('raw_orders') }}
```

**Model: models/staging/stg_customers.sql**

```text
select id as customer_id, name, upper(country) as country, cast(created_at as date) as created_date
from {{ ref('raw_customers') }}
```

**Model: models/marts/dim_customers.sql**

```text
select customer_id, name, country, created_date
from {{ ref('stg_customers') }}
```

**Model: models/marts/fct_orders.sql**

```text
select o.order_id, o.customer_id, o.order_date, o.amount
from {{ ref('stg_orders') }} o
where o.status = 'paid'
```

**Model: models/marts/rpt_daily_revenue.sql**

```text
select f.order_date, c.country, count(*) as orders, sum(f.amount) as revenue
from {{ ref('fct_orders') }} f
join {{ ref('dim_customers') }} c using (customer_id)
group by 1, 2
```

**Tests: models/marts/marts.yml**

```text
version: 2
models:
  - name: dim_customers
    columns:
      - name: customer_id
        data_tests: [unique, not_null]
  - name: fct_orders
    columns:
      - name: order_id
        data_tests: [unique, not_null]
      - name: customer_id
        data_tests:
          - relationships:
              arguments:
                to: ref('dim_customers')
                field: customer_id
  - name: stg_orders
    columns:
      - name: status
        data_tests:
          - accepted_values:
              arguments:
                values: ['paid', 'cancelled']
```

**Command**

```text
dbt build
```

**Query the result**

```sql
select order_date, country, orders, revenue from rpt_daily_revenue order by order_date, country
```

**Result:** dbt build passes every model, seed and test. The report shows 2026-12-01 DE 1 order 80.00, 2026-12-01 PT 1 order 120.50, and 2026-12-02 PT 1 order 60.00. The cancelled order is excluded, and the upper-case "PAID" status is counted because staging lower-cases it; without that, the accepted_values test would fail.

## Challenges and Lessons

- Declare the grain in the model's description; most modeling bugs are grain bugs
- Clean once in staging, so every mart uses the same rules
- Test keys and relationships everywhere; add business tests where money is involved
- Use snapshots for customer history (SCD 2) once attributes change over time
- Make large facts incremental, with a lookback for late updates

## Links

- Project Structure: Staging, Intermediate, Marts
- Data Tests and Unit Tests
- Dimensional Modeling (Kimball)
