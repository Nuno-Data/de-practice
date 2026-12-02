# Jinja and Macros

## Summary

Jinja adds variables, conditions, loops and reusable macros to SQL. Use it to remove meaningful repetition while keeping **compiled SQL readable**.

## Key Concepts

| Syntax | Purpose |
|---|---|
| {{ ... }} | Output an expression |
| {% ... %} | Control flow |
| {# ... #} | Comment |
| var() | Project input |
| target | Connection context |
| adapter | Platform operations |

- Macros run while dbt compiles or executes operations
- Never place untrusted values directly into SQL

## AWS and GCP

| Need | AWS Redshift | GCP BigQuery |
|---|---|---|
| Dialect differences | Adapter-dispatched macro | Adapter-dispatched macro |
| Environment value | Runtime environment | Runtime environment |

## Examples

**Macro: macros/clean_text.sql**

```text
{% macro clean_text(column_name) %}
    lower(trim({{ column_name }}))
{% endmacro %}
```

**Use a macro and loop: models/customer_flags.sql**

```text
{% set statuses = ['paid', 'new'] %}

select
    {{ clean_text("' PORTO '") }} as city
    {% for status in statuses %}
    , sum(case when status = '{{ status }}' then 1 else 0 end) as {{ status }}_count
    {% endfor %}
from (values ('paid'), ('paid'), ('new')) as orders(status)
```

**Use a variable: models/limited.sql**

```text
select * from range({{ var('row_limit', 3) }}) as numbers(id)
```

```text
dbt build --vars "row_limit: 5"
```

```sql
select * from customer_flags;
select count(*) from limited;
```

**Result:** porto, 2, 1. The limited model has 5 rows.

## Common Pitfalls

- Building a programming language inside SQL
- Hiding business rules in complex macros
- Forgetting to inspect compiled SQL

## Interview Questions

**1. When use a macro?**

For repeated stable logic or platform differences.

**2. Macro or model?**

A macro generates code. A model creates or represents data.

**3. How do you debug Jinja?**

Compile the model and inspect target SQL, values and logs.

## Links

- Functions, Arguments and Scope
- Seeds and Packages
