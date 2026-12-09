# Snowflake Essentials

## Summary

Snowflake separates managed storage, virtual-warehouse compute and cloud services. Learn **warehouses, roles, stages, micro-partitions, loading and cost controls** first.

## Key Concepts

| Feature | Purpose |
|---|---|
| Virtual warehouse | Independent compute |
| Database and schema | Organize objects |
| Stage | Access files |
| File format | Parse files |
| Snowpipe | Load arriving files |
| Stream and task | Track and process changes |
| Dynamic table | Maintain a transformed result to a target lag |
| Micro-partition | Automatic columnar storage unit |
| Time Travel | Query or recover earlier data |
| Zero-copy clone | Share existing storage until data diverges |

- Time Travel retention depends on object and edition settings
- Dynamic tables are not intended for freshness below 60 seconds
- Roles should receive only needed privileges

## Deep Dive

**Three layers, and which one costs**

Storage holds compressed columnar micro-partitions in object storage. Compute is virtual warehouses. Cloud services hold metadata, optimizer, security and transactions. You pay storage per month, warehouses per second while they run, and cloud services only when they exceed 10 percent of the daily warehouse use. A workload with thousands of tiny metadata queries can exceed it.

**Warehouse billing in detail**

XS is 1 credit per hour for standard warehouses, and each size doubles. Each start bills at least 60 seconds. A query of 3 seconds every 2 minutes with auto-suspend 60 runs about 63 seconds each time, roughly half of the hour. Suspend of 60 seconds is a good default, longer for BI where the SSD cache is valuable. Generation 2 and special warehouses have different rates, so check current ones.

**Micro-partitions and pruning**

Immutable blocks of 50 to 500 MB uncompressed, with minimum, maximum and distinct information per column. The query profile shows partitions scanned and total. 12 of 8,000 is excellent. 7,900 of 8,000 for a selective filter is a layout or expression problem. This is the first number to read in a profile.

**The query profile**

Read in order: partitions scanned, the most expensive operator, exploding joins (output rows far above input), bytes spilled to local and remote storage, queued time, and percentage from cache. Each has a remedy: filter or cluster, fix keys, pre-aggregate, larger warehouse, more clusters.

**Three caches**

Result cache for 24 hours, extended with each reuse to at most 31 days, needing no warehouse. Local disk cache on the warehouse, lost on suspend. Metadata answers plain counts and many min and max without compute. A repeated COUNT(*) is nearly free, which deceives people who benchmark.

**Time Travel and Fail-safe**

Time Travel is 1 day by default, up to 90 on Enterprise for permanent tables. Fail-safe is 7 further days accessible only by Snowflake support, and it is charged as storage. Transient tables have no Fail-safe and at most 1 day. A 1 TB staging table rewritten daily with 1 day plus 7 of Fail-safe stores around 8 extra TB. Make it transient. This saves real money and is a classic question.

**Streams and tasks**

A stream is a position on a table that returns changes since it was last used in a committed DML. Reading it with a select does not move it. Two consumers need two streams. A stream left unused longer than the retention can become stale and must be recreated. Tasks run SQL on a schedule or after others, and can check whether a stream has data so that empty runs do not start a warehouse.

**Dynamic tables**

You declare the query and target lag, Snowflake decides the refresh, incremental or full. Simpler than streams and tasks for pipelines of selects. Check the refresh mode, since some SQL forces full refresh. Streams and tasks remain for procedures and fine control.

**Loading**

COPY for planned batches, Snowpipe for files as they arrive, Snowpipe Streaming for rows. Use files of about 100 to 250 MB compressed. Use a storage integration rather than keys in SQL. ON_ERROR chooses between abort and skip. VALIDATION_MODE checks without loading.

**Roles**

Privileges go to roles, roles to roles, roles to users. Build access roles (read sales, write sales) and functional roles (analyst), and grant access roles to functional ones. Objects are owned by a role, so create them with the correct one. ACCOUNTADMIN only for account work with multifactor, SYSADMIN for objects, SECURITYADMIN and USERADMIN for grants and users. Future grants cover new tables.

**Semi-structured data**

VARIANT stores JSON and extracts common paths into columns. Performance suffers when a field mixes types or contains JSON null. Use VARIANT at the border and typed columns in staging.

**Cost of a suspend policy**

```python
def billed_seconds(every_s, query_s, suspend_s):
    active = max(60, query_s + suspend_s)
    return 3600 if active >= every_s else 3600 // every_s * active

print(billed_seconds(120, 3, 60), billed_seconds(600, 3, 60), billed_seconds(600, 3, 600))
```

**Output:** 1890 378 3600. Seconds billed per hour in a simplified model.

**Storage of a table rewritten every day**

```python
def stored_tb(table_tb, time_travel_days, fail_safe_days):
    return table_tb * (1 + time_travel_days + fail_safe_days)

print(stored_tb(1, 1, 7), stored_tb(1, 0, 0), stored_tb(1, 90, 7))
```

**Output:** 9 1 98. Permanent by default, transient with no Time Travel, and permanent with 90 days.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Host region | Snowflake on AWS | Snowflake on GCP |
| External stage | S3 | Cloud Storage |
| Events | S3 events | Cloud Storage and Pub/Sub |
| Comparable warehouse | Redshift | BigQuery |

## Examples

**Python: understand clone storage (simplified)**

```python
source = {"p1", "p2", "p3"}
clone = set(source)
shared_before = len(source | clone)
clone.remove("p3")
clone.add("p4")
print(shared_before, len(source | clone))
```

**Output:** 3, then 4. A changed partition adds storage.

**Python: estimate warehouse credits**

```python
credits_per_hour = {"XSMALL": 1, "SMALL": 2, "MEDIUM": 4}
print(credits_per_hour["SMALL"] * 30 / 60)
```

**Output:** 1.0 credit for 30 minutes in this simplified example. Check current billing rules.

**SQL: query semi-structured JSON (DuckDB practice)**

```sql
CREATE TABLE raw_events AS SELECT '{"order_id":10,"customer":{"city":"Porto"}}'::JSON AS body;
SELECT json_extract_string(body, '$.customer.city') AS city FROM raw_events;
```

**Result:** Porto. Snowflake uses VARIANT paths instead.

**Snowflake: setup**

```text
CREATE WAREHOUSE learning_wh WAREHOUSE_SIZE = 'XSMALL' AUTO_SUSPEND = 60 AUTO_RESUME = TRUE INITIALLY_SUSPENDED = TRUE;
CREATE DATABASE learning;
CREATE SCHEMA learning.raw;
CREATE ROLE learner;
GRANT USAGE ON WAREHOUSE learning_wh TO ROLE learner;
GRANT USAGE ON DATABASE learning TO ROLE learner;
GRANT USAGE ON SCHEMA learning.raw TO ROLE learner;
```

**Snowflake: JSON and flatten**

```text
SELECT
    body:order_id::NUMBER AS order_id,
    item.value:sku::STRING AS sku
FROM raw_orders,
LATERAL FLATTEN(input => body:items) AS item;
```

**Snowflake: dynamic table**

```text
CREATE DYNAMIC TABLE daily_sales
TARGET_LAG = '10 minutes'
WAREHOUSE = learning_wh
AS SELECT order_date, SUM(total) AS revenue FROM orders GROUP BY order_date;
```

**Snowflake: Time Travel and clone**

```text
SELECT * FROM orders AT (OFFSET => -3600);
CREATE TABLE orders_test CLONE orders;
```

## Common Pitfalls

- Using ACCOUNTADMIN for daily work
- Leaving warehouses without suitable auto-suspend
- Adding clustering keys too early
- Assuming clones never add storage
- Committing account details or credentials

## Interview Questions

**1. What is a virtual warehouse?**

An independent compute cluster.

**2. What is a micro-partition?**

An automatically created columnar storage unit with useful metadata.

**3. Stream, task or dynamic table?**

Streams track changes, tasks schedule work, and dynamic tables maintain query results to a target lag.

## Interview Answers in Depth

**Explain Snowflake architecture.**

**Strong answer:** One shared storage of immutable micro-partitions, independent virtual warehouses with local cache, and a services layer with metadata, optimizer and security. Because files are immutable and metadata points to them, cloning, Time Travel and concurrent readers are cheap. I isolate workloads by warehouse and control cost with size, suspend and monitors.

**Follow-up: why are small updates costly?** They rewrite whole micro-partitions.

**A Snowflake query is slow. What do you check?**

**Strong answer:** Profile: queued or executing, partitions scanned, exploding joins, spill, cache. Queueing means more clusters. Spill means less data or more memory. Poor pruning means filter form or clustering. I compare runs with the result cache off.

**Trap:** increasing the size first.

**Streams and tasks, or dynamic tables?**

**Strong answer:** Dynamic tables for declarative chains with a freshness target. Streams and tasks for procedural logic, custom merge, side effects or precise schedule. I check the refresh mode and cost for both.

## Links

- Star vs Snowflake Schema
- Batch Ingestion
