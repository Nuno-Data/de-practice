# Incremental Models

## Summary

Incremental models process only selected changes after the first build. They need **unique keys, late-data handling and proof that repeated runs agree**.

## Key Concepts

| Strategy | Behavior |
|---|---|
| append | Add rows |
| merge | Update and insert |
| delete+insert | Replace matching keys |
| insert_overwrite | Replace partitions where supported |
| microbatch | Process time ranges where supported |

- is_incremental is true only for an eligible existing incremental build
- Unique keys need deterministic source rows
- Full refresh rebuilds the model

## AWS and GCP

| Platform | Consider |
|---|---|
| AWS Redshift | merge or other adapter strategy |
| GCP BigQuery | merge, insert_overwrite or microbatch where supported |
| Athena | Adapter and table-format support |

## Examples

**Seed: seeds/order_changes.csv**

```text
id,city,version
1,Porto,1
2,Faro,1
2,Braga,2
3,Lisbon,2
```

**Model: models/current_orders.sql**

```text
{{ config(materialized='incremental', unique_key='id', incremental_strategy='delete+insert') }}

with available as (
    select * from {{ ref('order_changes') }}
    where version <= {{ var('through_version', 1) }}
), latest as (
    select * from available
    qualify row_number() over (partition by id order by version desc) = 1
)

select * from latest
{% if is_incremental() %}
where version >= (select max(version) from {{ this }})
{% endif %}
```

**Build, change and repeat**

```text
dbt build --vars "through_version: 1"
dbt build --vars "through_version: 2"
dbt build --vars "through_version: 2"
```

```sql
select * from current_orders order by id;
```

**Result:** 1 Porto, 2 Braga, 3 Lisbon. Repeating the second run adds nothing.

**Prove a full rebuild agrees**

```text
dbt build --full-refresh --vars "through_version: 2"
```

```sql
select count(*), sum(version) from current_orders;
```

**Result:** 3 rows and version sum 5

## Common Pitfalls

- Using only greater than the last timestamp
- Declaring a non-unique key
- Ignoring source deletes
- Never comparing with a full rebuild

## Interview Questions

**1. What does is_incremental do?**

It enables logic during an eligible incremental run.

**2. How do you handle late rows?**

Use a look-back window, deduplicate and upsert.

**3. How do you prove correctness?**

Repeat runs, test changes and compare with a full rebuild.

## Links

- Full vs Incremental Loads
- MERGE and Upserts
