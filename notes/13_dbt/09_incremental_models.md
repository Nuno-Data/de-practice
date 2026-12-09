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

## Deep Dive

**What really happens**

First run or full refresh: create table from the whole query. Later: dbt runs the query with is_incremental() true, stores it in a temporary relation, and applies the strategy to the existing table. is_incremental() is true only if the model is incremental, the table exists and there is no full refresh flag. So there are two different code paths, and both need tests.

**Four questions before writing one**

What identifies new or changed rows? How late can they arrive? What is the unique key? How do deletes arrive? If one answer is missing, the table will drift, and nobody will see it for months.

**The classic bug**

where updated_at > (select max(updated_at) from this). A row committed late with an older timestamp is skipped forever. Two rows with the same timestamp, one loaded before and one after, also: > skips the second. Use a lookback window with >= and a unique key, so repeated rows are merged. Lookback from measured lateness, for example three days.

**Strategies and their failure**

append: duplicates when run again. merge: scans the target for matches, costly without pruning, and source duplicates break it. delete+insert: removes matching keys then inserts, simple, and needs a transaction. insert_overwrite: replaces partitions, so a partition that receives only part of its rows loses the rest. That last sentence is an excellent interview point: when using insert_overwrite, select complete partitions.

**incremental_predicates**

Limits the target side of the merge, for example only the last 10 days. Cost falls from scanning 3 years to 10 days. Risk: a change to an older row is inserted as new, because no match is found within the limit, and creates a duplicate key. Keep the uniqueness test.

**Microbatch**

The model declares event_time, batch_size, begin and lookback. dbt splits into batches per day, filters upstream models with event_time automatically, and each batch can be retried or run in parallel. Backfill is --event-time-start and --event-time-end. No is_incremental() needed. Upstream models need event_time configured or each batch reads everything.

**Schema changes**

on_schema_change: ignore (default, a new column is not added), append_new_columns, sync_all_columns, fail. Old rows have null in the new column until refresh. Choose fail for important facts and decide consciously.

**Logic changes**

When the formula changes, old rows keep the old formula. Two definitions live in one table. Either full refresh, or backfill by period, or accept it and document from which date. Reviewers should ask it for each change of an incremental model.

**full_refresh: false**

For a table whose source history is gone, full refresh would destroy data. Set full_refresh false in config, and keep a backup. An accidental --full-refresh in production is a known disaster.

**Prove it**

Weekly: build the model fully in an audit schema for the last N days and compare count, sum and hash with the incremental one. Report difference. Without such a check, "incremental" means "probably correct".

**Lookback with >= catches a late row: models/late_fact.sql**

```text
{{ config(materialized='incremental', unique_key='id', incremental_strategy='delete+insert') }}
with src as (
    select * from (values
        (1, date '2026-01-01', 1), (2, date '2026-01-03', 1), (3, date '2026-01-02', 2)
    ) as t(id, day, arrived_in_run)
    where arrived_in_run <= {{ var('run', 1) }}
)

select id, day from src
{% if is_incremental() %}
where day >= (select max(day) from {{ this }}) - interval {{ var('lookback', 0) }} day
{% endif %}
```

**Row 3 arrives in run 2 with an older day**

```text
dbt build --vars "{run: 1}"
dbt build --vars "{run: 2, lookback: 0}"
```

```sql
select count(*) as without_lookback from late_fact;
```

```text
dbt build --vars "{run: 2, lookback: 3}"
dbt build --vars "{run: 2, lookback: 3}"
```

```sql
select count(*) as with_lookback, count(distinct id) as ids from late_fact;
```

**Result:** 2 without lookback, then 3 rows and 3 ids with it, also after repeating.

**Partial partition overwrite loses rows**

```python
table = {"2026-01-01": [1, 2, 3], "2026-01-02": [4]}
late_only = {"2026-01-01": [9]}
overwritten = {**table, **late_only}
complete = {**table, "2026-01-01": [1, 2, 3, 9]}
print(overwritten["2026-01-01"], complete["2026-01-01"])
```

**Output:** [9] [1, 2, 3, 9]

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

## Interview Answers in Depth

**How do you design an incremental model?**

**Strong answer:** I define change detection, lateness, unique key and deletes. I choose the strategy by platform and volume, add a lookback, deduplicate the source, limit the target scan, handle schema change, test uniqueness, and compare with a full build regularly. I also plan the backfill.

**Follow-up: what if the logic changes?** Backfill or full refresh, with a decision recorded.

**Your incremental table has duplicates. Why?**

**Strong answer:** append with a retry, missing or null unique key, source duplicates, a predicate that hides the match, or two concurrent runs. I find examples, fix the cause, rebuild affected periods, add a uniqueness test.

**Trap:** adding DISTINCT.

**Merge or insert_overwrite?**

**Strong answer:** Merge for scattered keyed changes. Insert_overwrite for rebuilding whole partitions, cheap and repeatable, if I select complete partitions.

## Links

- Full vs Incremental Loads
- MERGE and Upserts
