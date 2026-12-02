# Snapshots

## Summary

Snapshots keep **historical versions of changing records**. They can implement Type 2 history when the source overwrites current values.

## Key Concepts

| Strategy | Detects changes using |
|---|---|
| timestamp | Updated timestamp |
| check | Selected column values |
| Metadata | Meaning |
| dbt_valid_from | Start of version |
| dbt_valid_to | End of version |
| dbt_scd_id | Version identifier |

- A snapshot sees only states present when it runs
- Deletes need explicit configuration

## AWS and GCP

| Use | AWS | GCP |
|---|---|---|
| Warehouse snapshots | dbt on Redshift | dbt on BigQuery |
| Frequent changes | DMS or stream processing | Datastream or Dataflow |

## Examples

**Source versions: seeds/customer_versions.csv**

```text
id,city,version,updated_at
1,Porto,1,2026-01-01
1,Lisbon,2,2026-03-01
```

**Current source: models/customer_current.sql**

```text
{{ config(materialized='table') }}

select * from {{ ref('customer_versions') }}
where version <= {{ var('version', 1) }}
qualify row_number() over (partition by id order by version desc) = 1
```

**Snapshot: snapshots/customer_history.yml**

```text
snapshots:
  - name: customer_history
    relation: ref('customer_current')
    config:
      unique_key: id
      strategy: timestamp
      updated_at: updated_at
```

**Run two source states**

```text
dbt build --vars "version: 1"
dbt build --vars "version: 2"
```

```sql
select city, cast(dbt_valid_from as date), cast(dbt_valid_to as date) from customer_history order by dbt_valid_from;
```

**Result:** Porto is valid from January 1 to March 1. Lisbon starts March 1 and is current.

## Common Pitfalls

- Expecting every between-run change to appear
- Using an unreliable updated timestamp
- Editing snapshot history as an ordinary model

## Interview Questions

**1. Snapshot or incremental model?**

A snapshot keeps record versions. An incremental model updates a transformed relation.

**2. timestamp or check?**

timestamp uses a reliable change time. check compares selected values.

**3. What can a snapshot miss?**

Changes that occur and are replaced between runs.

## Links

- Slowly Changing Dimensions
- Change Data Capture
