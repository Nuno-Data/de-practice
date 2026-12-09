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

## Deep Dive

**Two moments**

Parse and compile happen before SQL is sent, so Jinja does not see rows unless you query with run_query. In the parse phase queries are not executed, the variable execute is false, and run_query returns nothing. A macro that uses the result without {% if execute %} fails at parse with an error about none. Nearly everyone meets this, and interviewers know it.

**What macros are good for**

Dialect differences, generic tests, a repeated calculation with parameters (cents to euro), schema naming, grants, pivot columns from a list. Not for: business logic that should be a model, saving four lines of SQL, or making SQL look like another language.

**Readable first**

Compiled SQL in target/compiled is what runs. If a reviewer cannot guess it from the model, the macro is too clever. Simple rule: repeat twice, extract at the third, and if the macro needs five parameters, reconsider.

**Whitespace and commas**

{%- and -%} remove whitespace. In loops use loop.last for commas. Look at the compiled result and not at the template.

**Macros or models?**

Macro: reuse of text. Model: reuse of results. A join used in three marts as a macro is executed three times. As a model once.

**Dispatch**

adapter.dispatch('datediff') selects default__, snowflake__ or bigquery__ versions. Packages such as dbt_utils do this, and dbt itself contains cross-database macros like dbt.date_trunc. Use them if you really have several platforms.

**run_query in practice**

To pivot by statuses found in the data you query distinct values. Danger: the schema then depends on data, a new status adds a column on Tuesday and contracts fail. Prefer a fixed list in var or seed, with a test that all statuses are in it.

**Injection and quoting**

A var is inserted as text. If it comes from outside, for example a web form that starts a job, it can change SQL. Validate against allowed values. Quote identifiers with adapter.quote.

**Operations**

dbt run-operation executes a macro: cleaning old CI schemas, granting, vacuum. Give it a dry run. A clean-up macro with a wrong prefix has deleted real schemas in real companies.

**Testing macros**

Unit tests on a model using the macro, or a small model with assertions, run for each adapter in CI. Test null, zero and negative.

**Documentation**

Macros can have descriptions and arguments in YAML. An undocumented macro with 200 users is an internal API without a manual.

**A tested macro: macros/cents.sql**

```text
{% macro cents_to_eur(column, digits=2) -%}
round({{ column }} / 100.0, {{ digits }})
{%- endmacro %}
```

**A pivot from a fixed list: models/status_pivot.sql**

```text
{% set statuses = ['paid', 'cancelled'] %}
with o as (
    select * from (values (1, 'paid', 1050), (2, 'cancelled', 300), (3, 'paid', 950)) as t(id, status, cents)
)

select
    count(*) as orders
    {%- for s in statuses %},
    sum(case when status = '{{ s }}' then {{ cents_to_eur('cents') }} else 0 end) as {{ s }}_eur
    {%- endfor %}
from o
```

```text
dbt build
```

```sql
select orders, paid_eur, cancelled_eur from status_pivot;
```

**Result:** 3, 20.0 and 3.0

**Guard a value that enters SQL**

```python
ALLOWED = {"paid", "cancelled"}

def status_filter(value):
    if value not in ALLOWED:
        raise ValueError("not allowed")
    return f"status = '{value}'"

print(status_filter("paid"))
try:
    status_filter("x' OR 1=1 --")
except ValueError as e:
    print(e)
```

**Output:** status = 'paid', then not allowed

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

## Interview Answers in Depth

**When do you write a macro?**

**Strong answer:** For repeated SQL text with small variation, platform differences or project conventions. I keep it small, documented and tested, and check compiled SQL. Shared data results are models.

**Trap:** hiding business rules in nested macros.

**Why does run_query fail during parse?**

**Strong answer:** dbt first renders to find dependencies without connecting, so there is no result. I guard with execute and provide a default. And I ask if compile-time data dependence is wise at all.

**Is Jinja SQL safe from injection?**

**Strong answer:** No, it is text substitution. Inputs must be trusted or validated against a list, and the job identity needs least privilege.

**Follow-up: how do you see the final SQL?** dbt compile and the target folder.

## Links

- Functions, Arguments and Scope
- Seeds and Packages
