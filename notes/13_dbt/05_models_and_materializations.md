# Models and Materializations

## Summary

A materialization controls **how a model's SQL becomes a database object**. Choose from freshness, build cost, query cost and maintenance.

## Key Concepts

| Materialization | Result | Good for |
|---|---|---|
| View | Stored query | Light staging |
| Table | Stored rows | Expensive or frequent reads |
| Incremental | Updated table | Large changing data |
| Ephemeral | Inlined query | Small reusable logic |

- A table is rebuilt unless another strategy is selected
- Ephemeral models do not create queryable relations

## Deep Dive

**It is a cost decision**

View: build costs nothing, every read pays. Table: build pays, reads are cheap. Incremental: build pays for changes, complexity is the price. Ephemeral: pasted into the consumer. Calculate: a query with cost 1, read 500 times a day, built once a day. View 500, table about 1 plus cheap reads. The same query read twice a day: view 2, table about 1 and more storage. No clear difference, so the simpler wins.

**What "create table" does**

On most warehouses dbt builds a new relation under a temporary name or uses create or replace, then swaps. Users see old or new, not empty. If the query fails, the old table remains. Grants and clustering are applied again by dbt, so set them in config and not by hand, or they are lost on the next run. This surprises many people.

**View chains**

Six views on top of each other look free. The optimizer expands all at read time, and the dashboard pays each time. Predicate pushdown may fail through window functions. Rule: after two or three logical steps, materialize. Find it by compiling the final query and reading the plan.

**Ephemeral is rarely right**

It cannot be queried for debugging, it makes compiled SQL long, and when used three times it is computed three times. Use for small renaming logic. A view is normally better.

**Materialized view and dynamic table**

Some adapters offer platform refresh. dbt manages definition and changes, the platform refreshes. Then freshness is not tied to the dbt run. Tests run only when dbt runs, so data may change between.

**Python models**

A function that returns a data frame, running on Snowpark, Databricks or BigQuery's Spark. Useful for a library that SQL lacks. Slower to start, harder to test. First ask whether SQL does it.

**Incremental is the last option**

It brings late data, schema changes, duplicates and drift. Begin with a table. Change when build time or cost hurts and the rule for "what is new" is clear.

**Custom materializations**

You can write your own, for example one that swaps partitions. Do it only with strong reason, as you own it through every upgrade.

**Contracts**

With an enforced contract dbt checks before building that columns and types match, and on platforms can add constraints. It prevents a silent type change. Use on public marts and not on every staging model.

**Changing a materialization**

From view to table: dbt drops and creates. From table to incremental: the first run after the change finds an existing table and treats it as incremental. Check the result or use full refresh. From incremental to table: the next run rebuilds everything, so plan the cost.

**Choosing in one sentence each**

Staging: view. Heavy intermediate used several times: table. Dimension: table. Large fact: incremental. Aggregates for dashboards: table. Rarely used: view.

**Read cost or build cost**

```python
def daily(reads, build, read_view, read_table):
    return {"view": reads * read_view, "table": build + reads * read_table}

for reads in (2, 500):
    cost = daily(reads, 1, 1, 0.01)
    print(reads, cost, min(cost, key=cost.get))
```

**Output:** 2 {'view': 2, 'table': 1.02} table, then 500 {'view': 500, 'table': 6.0} table. Storage and refresh work can reverse the first, small difference.

**Inspect what was created: models/base_v.sql**

```text
{{ config(materialized='view') }}
select 1 as id, 10 as amount
```

**A model with an enforced contract: models/total_t.sql**

```text
{{ config(materialized='table') }}
select id, amount * 2 as amount from {{ ref('base_v') }}
```

**The contract: models/contract.yml**

```text
version: 2
models:
  - name: total_t
    config:
      contract: {enforced: true}
    columns:
      - name: id
        data_type: integer
      - name: amount
        data_type: integer
```

```text
dbt build
```

```sql
select table_name, table_type from information_schema.tables order by table_name;
```

**Result:** base_v is a VIEW and total_t is a BASE TABLE. A different type in the contract would stop the build.

## AWS and GCP

| Materialization | AWS Redshift | GCP BigQuery |
|---|---|---|
| View and table | Supported | Supported |
| Incremental | Supported strategies vary | Supported strategies vary |
| Materialized view | Adapter support | Adapter support |

## Examples

**View: models/view_model.sql**

```text
{{ config(materialized='view') }}

select 1 as id, 20 as amount
```

**Ephemeral: models/ephemeral_model.sql**

```text
{{ config(materialized='ephemeral') }}

select id, amount * 2 as doubled from {{ ref('view_model') }}
```

**Table: models/table_model.sql**

```text
{{ config(materialized='table') }}

select * from {{ ref('ephemeral_model') }}
```

```text
dbt build
```

```sql
select table_name, table_type from information_schema.tables order by table_name;
select * from table_model;
```

**Result:** table_model is a table and view_model is a view. There is no ephemeral object. The value is 40.

## Common Pitfalls

- Materializing every model as a table
- Using long chains of ephemeral models
- Choosing incremental before proving the need

## Interview Questions

**1. View or table?**

A view computes when queried. A table stores results.

**2. What is ephemeral?**

SQL inlined into models that reference it.

**3. When use incremental?**

When rebuilding is too expensive and changes are reliable.

## Interview Answers in Depth

**View, table or incremental?**

**Strong answer:** I compare build cost, number of reads, freshness and complexity. Views for light staging, tables for frequently read or heavy results, incremental when a full build is too slow or expensive and changes can be identified safely. I measure and change later, since it is one setting.

**Trap:** making everything incremental for performance.

**Permissions disappear after each dbt run. Why?**

**Strong answer:** The relation is replaced, so manual grants vanish. I define grants in dbt config or use future grants on the schema.

**What is a dbt contract?**

**Strong answer:** A declared list of columns and types, enforced at build time. A change that breaks it fails before users see it. I use it with versions on models which other teams consume.

**Follow-up: contract or test?** A contract checks shape before the build, a data test checks values after it.

## Links

- Materialized Views and Caching
- Incremental Models
