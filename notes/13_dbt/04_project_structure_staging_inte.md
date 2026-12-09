# Project Structure: Staging, Intermediate, Marts

## Summary

Organize models by responsibility. **Staging cleans sources, intermediate combines logic, and marts serve users.**

## Key Concepts

| Layer | Typical rule |
|---|---|
| Staging | One source entity, clear names and types |
| Intermediate | Reusable joins or calculations |
| Marts | Business grain and definitions |

- A downstream layer should use ref rather than hardcoded names
- Folder settings can control schemas and materialization

## Deep Dive

**Structure answers "where would I look?"**

A new colleague searching for how revenue is calculated should need one minute. Folder and name give it: models/marts/finance/fct_revenue.sql. Structure is for readers. A perfect diagram with names such as tmp_final2 fails.

**Staging: one model per source table**

Only here source() appears. Rename, cast, trim, convert units and time zones, map codes, deduplicate technical repeats. No joins, no aggregation. Usually views. Name stg_source__entity, with two underscores, so that stg_shop__orders tells system and entity. If the source changes a column name, exactly one file changes. That sentence is the reason for the layer.

**Intermediate: verbs**

Put logic needed by several marts or too complex for one query: int_orders_pivoted_to_payments, int_sessions_grouped. Names describe the action. Do not expose them to BI. Two to three steps are usual, and if each mart has its own private chain, keep it in the mart's folder.

**Marts: nouns and business grain**

fct_orders, dim_customers, with a YAML description of the grain, primary key test, owner and contract. Wide enough for users. One folder per business domain.

**Rules that can be checked**

Marts never use source(). Staging never uses another model, except base models. No model without a primary key test. No chain of more than, say, eight views. Packages such as dbt_project_evaluator check these in CI. Rules without a check are wishes.

**Base models**

If one source has the same table in 12 regions, base models union them before staging. Use rarely.

**CTE style**

Import CTEs at the top with ref, logical CTEs in the middle, one final select. Readers see inputs at once and can debug by selecting from any CTE. Engines today usually inline CTEs, so it costs nothing, though a CTE used many times may be calculated many times. Check the plan when large.

**How many layers? Count and decide**

With 10 sources, 60 staging models, 25 intermediate and 30 marts, the project is ordinary. With 60 staging, 300 intermediate and 400 marts, people are copying. Look at the ratio of marts to readers and delete.

**Domains and large projects**

Beyond perhaps 500 to 1,000 models, parse time and ownership become difficult. Groups and access (private, protected, public) define what other teams may use. Contracts and versions make public models stable. Later split into several projects with cross-project references.

**Model versions**

A breaking change to a public model is published as version 2 beside version 1, with deprecation date. Consumers move. This is API thinking in SQL, and few candidates mention it.

**Moving an old project**

Do not rename 400 models. Choose one domain, build the new path, compare totals against the old table, switch consumers, delete. Use a thin view with the old name for a while.

**Change in a source name touches one file: seeds/raw_shop.csv**

```text
order_no,CITY_NAME,amt_cents
1, Porto ,5000
2,LISBON,2550
```

**Staging: models/stg_shop__orders.sql**

```text
select
    cast(order_no as integer) as order_id,
    lower(trim(city_name)) as city,
    amt_cents / 100.0 as amount_eur
from {{ ref('raw_shop') }}
```

**Mart: models/fct_orders.sql**

```text
with orders as (
    select * from {{ ref('stg_shop__orders') }}
)

select order_id, city, amount_eur from orders
```

```text
dbt build
```

```sql
select city, round(amount_eur, 2) from fct_orders order by order_id;
```

**Result:** porto 50.0 and lisbon 25.5. The mart knows nothing about CITY_NAME or cents.

**Check a structure rule**

```python
models = {"fct_orders": ["source.shop.orders"], "dim_customer": ["stg_shop__customers"], "stg_shop__customers": ["source.shop.customers"]}
bad = [m for m, parents in models.items() if m.startswith(("fct_", "dim_")) and any(p.startswith("source.") for p in parents)]
print(bad)
```

**Output:** ['fct_orders']

## AWS and GCP

| Layer | AWS Redshift | GCP BigQuery |
|---|---|---|
| Staging | Staging schema | Staging dataset |
| Intermediate | Internal schema | Internal dataset |
| Mart | Business schema | Business dataset |

## Examples

**Seed: seeds/raw_orders.csv**

```text
ID,City,Total
1, porto ,50
2,LISBON,20
```

**Staging: models/staging/stg_orders.sql**

```text
select
    cast("ID" as integer) as order_id,
    lower(trim("City")) as city,
    cast("Total" as decimal(10, 2)) as total
from {{ ref('raw_orders') }}
```

**Intermediate: models/intermediate/int_paid_orders.sql**

```text
select * from {{ ref('stg_orders') }} where total > 0
```

**Mart: models/marts/fct_city_revenue.sql**

```text
{{ config(materialized='table') }}

select city, sum(total) as revenue
from {{ ref('int_paid_orders') }}
group by city
```

```text
dbt build
```

```sql
select * from fct_city_revenue order by city;
```

**Result:** lisbon 20.00, porto 50.00

## Common Pitfalls

- Joining everything in staging
- Building a layer with no responsibility
- Letting a mart read source tables directly

## Interview Questions

**1. What belongs in staging?**

Source-level naming, typing and light cleaning.

**2. Why use intermediate models?**

To name and reuse complex logic.

**3. What should a mart define?**

A business grain, measures, dimensions and owner.

## Interview Answers in Depth

**How do you structure a dbt project?**

**Strong answer:** Staging one to one with sources, intermediate for shared or complex steps, marts by domain with business grain. Names show the role. Rules are checked in CI: only staging reads sources, every model has a key test, marts have owner and contract. I add complexity only when needed.

**Follow-up: where do you put a filter for test customers?** A flag in staging, the filter in marts, so the raw meaning is not lost.

**Two marts need the same logic. What do you do?**

**Strong answer:** Extract it to an intermediate model with its own tests, and refer to it from both. Not a macro, unless the repetition is SQL text rather than data.

**Trap:** copying the CTE.

**When would you split a dbt project?**

**Strong answer:** When teams with different release cycles block each other or parsing is slow. I first use groups, access and contracts. Splitting adds coordination, so public interfaces must be stable.

## Links

- Warehouse Architecture and Layers
- Dimensional Modeling (Kimball)
