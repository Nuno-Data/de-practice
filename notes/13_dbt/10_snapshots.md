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

## Deep Dive

**What a snapshot is for**

The source overwrites. Tomorrow the old value is gone and no SQL can bring it back. A snapshot photographs on each run and keeps versions with valid_from and valid_to. It is the only dbt object which cannot be rebuilt, so treat it like a database: backup, no experiments, separate schema, full care in refactoring.

**How one run works**

Compare the current result with open versions by unique_key. Changed: close the old version with a time, insert the new one. New: insert. Missing: depends on hard_deletes. Unchanged: nothing. All in one merge.

**timestamp or check**

timestamp uses a reliable updated_at. It is cheap, and valid_from is the source's time. check compares columns and needs no timestamp, but valid_from is the run's time, and check_cols: all reacts to unimportant columns such as last_login, which creates a version a day for each customer. 1 million customers x 365 days = 365 million rows. Choose columns deliberately.

**What is lost**

Changes between two runs. A price that goes 10, 12, 11 between daily runs shows 10 and 11. If every change matters (audit, pricing), use CDC. Being precise about this gap is the mark of a good answer.

**Hard deletes**

ignore: the version stays open, so a deleted customer looks active for ever. invalidate: closes the version. new_record: adds a version marked deleted. Choose explicitly. And be careful: if the source extraction is incomplete, invalidate closes millions of versions. Put a volume check before the snapshot.

**Where to snapshot**

As close to raw as possible, with little logic: select columns, perhaps rename. If logic is in the snapshot and has an error, history is wrong forever. If logic is after it, you can repair by rebuilding. Snapshot raw, transform later.

**Using it downstream**

Join a fact to the version valid at the event time: event >= valid_from and (event < valid_to or valid_to is null). Half-open intervals, no gap, no double match. Newer versions allow a far date instead of null for current rows (dbt_valid_to_current), and then plain between-like conditions become simpler. For history before the first run, decide: first version valid from the beginning of time or unknown.

**First run problem**

All records begin at the first run or updated_at, so older facts find no version. Extend the first valid_from to an early date in a downstream model and mark it as assumed.

**Unique key problems**

Duplicate keys in the source make unpredictable or failing merges. Add a uniqueness test before the snapshot. Combined keys are supported as a list in recent versions.

**Schema changes**

New columns are added. Old versions have null, which does not mean the value was empty then. Removed columns stay in history.

**Migrations**

Moving a snapshot means copying the table including metadata columns, then running and verifying that no new versions appear. Count versions before and after.

**Join to the version valid at the event**

```sql
CREATE OR REPLACE TABLE hist AS SELECT * FROM (VALUES
    (1, 'Porto', DATE '2026-01-01', DATE '2026-02-01'), (1, 'Lisbon', DATE '2026-02-01', NULL)
) AS t(customer_id, city, valid_from, valid_to);
CREATE OR REPLACE TABLE orders AS SELECT * FROM (VALUES
    (10, 1, DATE '2026-01-31'), (11, 1, DATE '2026-02-01'), (12, 1, DATE '2025-12-01')
) AS t(order_id, customer_id, day);
SELECT order_id, city FROM orders AS o
LEFT JOIN hist AS h ON h.customer_id = o.customer_id AND o.day >= h.valid_from AND (o.day < h.valid_to OR h.valid_to IS NULL)
ORDER BY order_id;
```

**Result:** order 10 is Porto, 11 is Lisbon, and 12 has no version because it is older than the first snapshot.

**What daily photographs miss**

```python
changes = [(8, 10), (11, 12), (15, 11), (30, 14)]
def at(hour):
    return [v for h, v in changes if h <= hour][-1]
seen = [at(h) for h in (9, 24, 33)]
print(seen, [v for _, v in changes])
```

**Output:** [10, 11, 14] [10, 12, 11, 14]. The value 12 was never recorded.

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

## Interview Answers in Depth

**How do dbt snapshots implement Type 2 history?**

**Strong answer:** On each run dbt compares source rows with open versions by key, using a timestamp or selected columns, closes changed versions and inserts new ones with validity. Facts join by time with half-open intervals. It records states seen at runs, so intermediate changes are lost.

**Follow-up: deletes?** hard_deletes must be set, with a volume check before.

**Snapshots or CDC?**

**Strong answer:** Snapshots for slowly changing data with daily precision and simple operation. CDC when every change, order and exact time matters or the volume is high.

**Trap:** saying snapshots capture all changes.

**Can you rebuild a snapshot?**

**Strong answer:** No, unless raw states were kept, for example dated extracts that can be replayed. So I back up, protect from full refresh, and keep logic out of it.

## Links

- Slowly Changing Dimensions
- Change Data Capture
