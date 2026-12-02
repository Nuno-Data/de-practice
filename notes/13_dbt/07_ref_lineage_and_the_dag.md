# ref, Lineage and the DAG

## Summary

**ref** resolves a relation and adds a dependency. dbt uses dependencies to build the graph, select nodes and show lineage.

## Key Concepts

| Selector | Meaning |
|---|---|
| model | One model |
| model+ | Model and downstream |
| +model | Model and upstream |
| +model+ | Both directions |
| tag:name | Resources with a tag |
| state:modified | Changed resources |

- A cycle is invalid
- Hardcoded relation names hide dependencies

## AWS and GCP

| Lineage need | AWS | GCP |
|---|---|---|
| Catalog | Glue and governance tools | Knowledge Catalog |
| Publish dbt artifacts | S3 or metadata platform | Cloud Storage or metadata platform |

## Examples

**models/a.sql**

```text
select 1 as id
```

**models/b.sql**

```text
select id + 1 as id from {{ ref('a') }}
```

**models/c.sql**

```text
{{ config(tags=['reporting']) }}

select id + 1 as id from {{ ref('b') }}
```

**Explore and build selected parts**

```text
dbt ls --select +c
dbt build --select +c
dbt build --select b+
dbt build --select tag:reporting
```

```sql
select * from c;
```

**Result:** 3

## Common Pitfalls

- Hardcoding built table names
- Selecting a model without its needed parents
- Creating unnecessary dependencies

## Interview Questions

**1. What does ref do?**

It resolves a relation and adds graph lineage.

**2. What does +model mean?**

The model and its ancestors.

**3. Why does lineage matter?**

For build order, impact analysis, debugging and documentation.

## Links

- DAGs, Tasks and Dependencies
- Data Lineage
