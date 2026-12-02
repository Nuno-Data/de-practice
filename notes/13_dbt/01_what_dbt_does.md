# What dbt Does

## Summary

dbt transforms data with SQL models, dependencies, tests and documentation. It runs transformations **inside a data platform** rather than extracting data itself.

## Key Concepts

| dbt does | Another tool may do |
|---|---|
| Build SQL models | Extract source data |
| Resolve dependencies | Store all raw data |
| Test transformations | Operate the platform |
| Document lineage | Replace every orchestrator |

- A model is usually a SELECT statement
- dbt turns references into a dependency graph

## AWS and GCP

| Platform | AWS | GCP |
|---|---|---|
| Warehouse | Redshift | BigQuery |
| Lake SQL | Athena | BigQuery and compatible engines |
| Scheduling | MWAA | Managed Service for Apache Airflow |

## Examples

**Seed: seeds/raw_orders.csv**

```text
id,city,total
1,Porto,50
2,Lisbon,20
3,Porto,30
```

**Model: models/city_sales.sql**

```text
select city, sum(total) as revenue
from {{ ref('raw_orders') }}
group by city
```

**Build it**

```text
dbt build
```

**Query the result**

```sql
select * from city_sales order by city;
```

**Result:** Lisbon 20, Porto 80

## Common Pitfalls

- Using dbt as an extraction tool
- Assuming a successful model is correct without tests
- Copying SQL instead of using shared models

## Interview Questions

**1. Where does dbt fit?**

Mainly in transformation, after data reaches a platform.

**2. What does dbt add to SQL?**

Dependencies, environments, tests, documentation and repeatable builds.

**3. Is dbt an orchestrator?**

It orders its own graph, but broader workflows may need another orchestrator.

## Links

- ETL vs ELT
- Warehouse Architecture and Layers
