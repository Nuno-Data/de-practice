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

## Links

- Star vs Snowflake Schema
- Batch Ingestion
