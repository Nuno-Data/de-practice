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

## Deep Dive

**Why ref matters more than it looks**

A hardcoded analytics.prod.orders works in development too, by reading production, and nobody notices until the CI tests validate production tables instead of the changed ones. ref gives environment, order, lineage, impact analysis and deferral. A hardcoded name silently removes all. That is the strongest answer to "why ref?".

**The graph is a plan**

From the manifest dbt builds a directed graph of sources, seeds, models, snapshots, tests and exposures. It must have no cycles. If A needs B and B needs A, the design mixes two grains: extract the common part as a third model.

**Selection language**

Plus adds parents or children, with a number for the distance (2+my_model). Tags, paths, config (config.materialized:incremental), source:, exposure:, state:modified, result:error. A space means union, a comma means intersection. --exclude subtracts. tag:finance,config.materialized:table takes tables with the finance tag. Put complex selections into selectors.yml with a name, so that jobs do not hold hidden logic.

**Impact before change**

dbt ls --select my_model+ --resource-type model shows who depends on you. Add exposures and you see dashboards. If 60 models depend on a staging column, plan the change as add, migrate, remove. Doing this before coding is what seniors do.

**Tests belong to the graph**

With dbt build, tests of a model run after it and before its children. If an error test fails, children are skipped. So bad data stops early. With dbt run followed by dbt test, the whole chain is built on bad data before anyone looks. Prefer build.

**Reading lineage critically**

It is table-level in classic Core. Dynamic SQL, hardcoded names and work outside dbt are missing. A macro that uses run_query to find tables hides dependencies: add -- depends_on: {{ ref('x') }}.

**Shape of a healthy graph**

Wide at staging, narrower in the middle, wide at marts, no edges from marts back to staging. Signs of trouble: one model with 90 children (bottleneck, everyone waits), chains of 15 (long critical path), many leaves without exposures (nobody uses them).

**Deferral**

In development --defer with a production manifest uses production relations for parents that you did not build. You change one mart and need not build 200 parents. The relation is chosen at compile time through ref, and that works only with ref.

**Parallel branches**

Threads execute any node whose parents are complete. A bottleneck with 25 minutes sets a floor. Split it or make it incremental and the whole run shortens, while speeding a side branch changes nothing.

**Custom ref errors**

Two models with the same name in one project are an error. Between packages use ref('package', 'model').

**Selecting parts of a graph: models/a1.sql**

```text
select 1 as id
```

**models/b1.sql**

```text
{{ config(tags=['finance']) }}
select id from {{ ref('a1') }}
```

**models/b2.sql**

```text
select id from {{ ref('a1') }}
```

**models/c1.sql**

```text
{{ config(tags=['finance']) }}
select b1.id from {{ ref('b1') }} as b1 join {{ ref('b2') }} as b2 using (id)
```

```text
dbt ls --select a1+1
dbt ls --select +c1,tag:finance
dbt build --select +c1
```

```sql
select count(*) from c1;
```

**Result:** 1 row. The first selection lists a1, b1 and b2, and the second b1 and c1.

**Who is affected?**

```python
children = {"stg_orders": ["int_orders"], "int_orders": ["fct_orders", "fct_returns"], "fct_orders": ["dash_sales"], "fct_returns": [], "dash_sales": []}

def downstream(node):
    found = []
    for c in children[node]:
        found += [c] + downstream(c)
    return found

print(sorted(set(downstream("stg_orders"))), downstream("fct_returns"))
```

**Output:** ['dash_sales', 'fct_orders', 'fct_returns', 'int_orders'] []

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

## Interview Answers in Depth

**What does ref do?**

**Strong answer:** It resolves the relation for the current environment and creates the dependency. That gives order, parallelism, selection, lineage, deferral and isolated CI. A hardcoded name breaks all these without an error.

**Trap:** answering only "it gets the table name".

**dbt run and dbt test, or dbt build?**

**Strong answer:** build runs seeds, snapshots, models and tests in graph order, so a failing test stops its descendants. With run and then test, users may already read bad data. I use build in production.

**Follow-up: can users see the bad table itself?** Yes, the model was built before its test. For critical tables I use write-audit-publish, such as building in an audit schema and swapping.

**You want to remove a column. How do you find the effect?**

**Strong answer:** Downstream list, text search, exposures, query history and contracts. Then deprecate with notice, and remove after usage is zero.

## Links

- DAGs, Tasks and Dependencies
- Data Lineage
