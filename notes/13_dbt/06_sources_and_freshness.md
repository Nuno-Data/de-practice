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

## Deep Dive

**A source is the border**

Everything before it belongs to someone else. Declaring it gives lineage from the raw table, one place to change database names, tests at the entry, a freshness rule and an owner to call. A raw name typed into SQL loses all five.

**Freshness answers "did data arrive?"**

dbt source freshness asks max(loaded_at_field) and compares with the time now. Use the load time of your pipeline and not the event time, since on a quiet night there may be no events though the pipeline is healthy. And use UTC. A common error: loaded_at in local time gives one hour of false alarms twice a year.

**Set limits from reality**

Look at the last 60 arrivals. If 95 percent come within 70 minutes and the longest normal is 110, warn after 2 hours and error after 4. Limits chosen from hope produce ignored alarms. Weekends need a different rule, for example a filter or a schedule for the check.

**Metadata freshness**

Some adapters can use the table's last modification from the warehouse's metadata, with no query. Cheap for 500 sources. But an empty load or a vacuum may count as change on some platforms, so know what it measures.

**What freshness does not tell**

A table refreshed a minute ago with 3 rows instead of 3 million is fresh. Add volume tests (compare with the same weekday), key tests, and a test for the newest event per important segment. One shop of 200 may have stopped, while max over all shops looks perfect. That is the best example for an interview.

**What to do with stale data**

Choose per mart: stop and keep yesterday, or build and mark as stale. dbt build --select source_status:fresher+ rebuilds only what depends on sources with new data. This can save much cost when only few sources change per hour.

**Tests on sources**

unique and not_null on the key, accepted values for status, relationships only when the source promises it. Set severity: warn for what you cannot repair, error for what would break results. Store failures to show the source team concrete rows.

**Contracts with producers**

The best freshness test is an agreement: schema, time, meaning, notice of changes, person. Tests verify the agreement. If a column disappears each month, more tests do not help, a conversation does.

**Source overrides per environment**

The database or schema in the source YAML can use variables or target, so that CI reads a small copy. Keep it simple: a function with six conditions hides where data comes from.

**Naming**

Source name is the system (shop, stripe), table is the entity, with identifier if the physical name is ugly. Then staging is stg_shop__orders.

**Scale**

Generating YAML for 300 tables by hand is not useful, use codegen, but add owner and freshness by a person for the ten that matter.

**One stopped segment hides in the maximum**

```sql
CREATE OR REPLACE TABLE raw_sales AS SELECT * FROM (VALUES
    ('north', TIMESTAMP '2026-01-10 11:50'), ('south', TIMESTAMP '2026-01-10 11:55'), ('west', TIMESTAMP '2026-01-08 09:00')
) AS t(shop, loaded_at);
SELECT date_diff('minute', MAX(loaded_at), TIMESTAMP '2026-01-10 12:00') AS overall_minutes FROM raw_sales;
SELECT shop, date_diff('hour', MAX(loaded_at), TIMESTAMP '2026-01-10 12:00') AS hours_old
FROM raw_sales GROUP BY shop HAVING hours_old > 6;
```

**Result:** 5 minutes overall, while west is 51 hours old.

**Limits from history**

```python
arrivals = sorted([48, 50, 52, 55, 55, 58, 60, 61, 63, 64, 66, 67, 68, 70, 70, 72, 75, 80, 95, 110])
p95 = arrivals[int(0.95 * len(arrivals)) - 1]
print(p95, max(arrivals), "warn", 2 * 60, "error", 4 * 60)
```

**Output:** 95 110 warn 120 error 240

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

## Interview Answers in Depth

**How do you know that your sources are healthy?**

**Strong answer:** Freshness by load time, volume against the same weekday, key tests, newest record per important segment, and schema checks. Limits come from history. Failures go to an owner, and marts state whether they stop or continue with a warning.

**Follow-up: max(loaded_at) is recent but data is missing?** One partition or segment stopped, so I check per segment.

**Should a failed source test stop the pipeline?**

**Strong answer:** If results would be wrong, yes for the dependent branch. If it is cosmetic, warn. Independent branches continue. I decide in advance with the consumer.

**Trap:** everything is an error, so everyone disables tests.

**How would you save cost with sources?**

**Strong answer:** Build only models downstream of sources that received data, use cheap metadata freshness, and align schedules with arrival.

## Links

- Source Systems and Data Contracts
- Freshness, Volume and Completeness Checks
