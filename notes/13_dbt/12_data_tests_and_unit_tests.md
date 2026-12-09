# Data Tests and Unit Tests

## Summary

**Data tests** check built or source data. **Unit tests** check model logic with controlled input. Use both at useful boundaries.

## Key Concepts

| Test | Checks |
|---|---|
| Generic | Reusable rule such as unique |
| Singular | Custom query |
| Unit | Expected transformation output |
| Contract | Declared model columns and types |

- A data test fails when its query returns rows
- Severity can separate warnings and errors

## Deep Dive

**Two different questions**

A data test asks: is the data I have now acceptable? A unit test asks: is my logic right for these given rows? Data tests fail because the source changed while code is correct. Unit tests fail because code is wrong even if today's data does not show it. A project needs both, and candidates often describe only the first.

**How a data test works**

It is a SELECT that returns bad rows. Zero rows pass. unique becomes group by having count greater than one. So any rule you can write as "find the violations" is a test: sum of lines not equal to order total, more than one current version, revenue negative on a paid order.

**Severity with numbers**

warn_if and error_if accept thresholds: warn above 10, error above 1000. store_failures keeps bad rows in a table, so a person can see them. where limits to recent data, so that one old known case does not fail forever, and cost stays low. A test with where on 3 days costs a tiny part of a full scan.

**Cost of tests**

800 models with 5 tests is 4,000 queries per run. Some scan billions of rows. Order by value: primary keys of marts, relationships of important facts, accepted values for statuses that drive logic, reconciliation with the source. Remove tests that never could fail, such as not_null on a column created with coalesce.

**Where to put them**

Sources: what would break us. Staging: key unique after deduplication. Marts: grain, totals, business rules. Do not repeat the same test on each layer unless something between may break it.

**Unit tests**

Given rows for each input, expected rows out. Only relevant columns are needed. Override macros, vars and is_incremental, so you can test the incremental path with input this. Good for: boundaries of dates, null handling, window ranking, currency, status rules. Not for: checking that SUM sums. They run before the model in dbt build, and in CI only, since inputs do not change in production.

**Regression tests**

audit_helper style comparison of old and new table: how many rows are equal, differ, missing. For a refactoring this is the strongest proof. Unit tests prove cases you thought of, comparison shows those you did not.

**Anomaly tests**

Row count outside the usual for that weekday, null rate jump, distribution change. Use wide limits and a warning first. They find what no rule predicted.

**Flaky tests**

A test that depends on the current date or on a parallel load fails at random and teaches people to ignore red. Fix the time with a variable or remove the test.

**What to do when one fails**

Who is called, what stops, what users see. A test without owner is noise. Rate of failures leading to action is the measure of a test suite.

**Coverage**

Do not count tests. Count: every mart has a key test, every source a freshness rule, every disputed metric a reconciliation, every rule with a past incident a test.

**Unit test the incremental path: models/inc.sql**

```text
{{ config(materialized='incremental', unique_key='id', incremental_strategy='delete+insert') }}
select id, version from {{ ref('changes') }}
{% if is_incremental() %}
where version > (select max(version) from {{ this }})
{% endif %}
```

**Input: models/changes.sql**

```text
select 1 as id, 1 as version
```

**Tests: models/inc.yml**

```text
version: 2
models:
  - name: inc
    columns:
      - name: id
        data_tests:
          - unique
          - not_null:
              config: {severity: warn, warn_if: ">10"}
unit_tests:
  - name: only_newer_versions
    model: inc
    overrides:
      macros: {is_incremental: true}
    given:
      - input: ref('changes')
        rows:
          - {id: 1, version: 1}
          - {id: 2, version: 5}
      - input: this
        rows:
          - {id: 1, version: 3}
    expect:
      rows:
        - {id: 2, version: 5}
```

```text
dbt run --empty
dbt build
```

```sql
select count(*) from information_schema.tables where table_name = 'inc';
```

**Result:** 1. The unit test passes without any real version 5 in the data. Starting with dbt build fails: dbt needs the table to exist to learn the columns of this. In CI, create it first with dbt clone or dbt run --empty.

**A data test is a query for violations**

```sql
CREATE OR REPLACE TABLE ord AS SELECT * FROM (VALUES (1, 100), (2, 50)) AS t(id, total);
CREATE OR REPLACE TABLE lines AS SELECT * FROM (VALUES (1, 60), (1, 40), (2, 45)) AS t(order_id, amount);
SELECT o.id, o.total, SUM(l.amount) AS line_total FROM ord AS o JOIN lines AS l ON l.order_id = o.id
GROUP BY o.id, o.total HAVING SUM(l.amount) <> o.total;
```

**Result:** order 2 has 50 but its lines sum to 45, so the test fails.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Run in CI | CodeBuild or GitHub Actions | Cloud Build or GitHub Actions |
| Test warehouse | Isolated Redshift schema | Isolated BigQuery dataset |

## Examples

**Input: seeds/raw_orders.csv**

```text
id,status,total
1,paid,50
2,cancelled,20
```

**Model: models/fct_orders.sql**

```text
select id, status, case when status = 'paid' then total else 0 end as net_total
from {{ ref('raw_orders') }}
```

**Generic and unit tests: models/tests.yml**

```text
version: 2
models:
  - name: fct_orders
    columns:
      - name: id
        data_tests: [unique, not_null]
      - name: status
        data_tests:
          - accepted_values:
              arguments:
                values: [paid, cancelled]
unit_tests:
  - name: cancelled_orders_have_zero_total
    model: fct_orders
    given:
      - input: ref('raw_orders')
        rows:
          - {id: 9, status: cancelled, total: 100}
    expect:
      rows:
        - {id: 9, status: cancelled, net_total: 0}
```

**Singular test: tests/assert_nonnegative_total.sql**

```text
select * from {{ ref('fct_orders') }} where net_total < 0
```

```text
dbt build
```

```sql
select sum(net_total) from fct_orders;
```

**Result:** 50, with the data tests and unit test passing

## Common Pitfalls

- Testing only unique and not null
- Copying the model's logic into its test
- Ignoring warnings and test ownership

## Interview Questions

**1. Data or unit test?**

Data tests check real data. Unit tests check controlled logic.

**2. How does a singular test fail?**

Its query returns one or more rows.

**3. What should be tested?**

Keys, relationships, rules, totals, edge cases and important failures.

## Interview Answers in Depth

**What is the difference between data tests and unit tests in dbt?**

**Strong answer:** Data tests query built data for violations on each run. Unit tests run logic on fixed rows before building and belong mainly in CI. I use unit tests for difficult rules and incremental paths, data tests for keys, relations and reconciliation.

**Trap:** saying dbt tests prevent bad data from being written. The table exists when its test runs.

**A test fails every Monday. What do you do?**

**Strong answer:** Look at stored failures. If it is real, fix the cause or handle weekend behavior. If the rule is wrong, correct it. I never silence it without a decision.

**Testing costs 30 percent of our warehouse bill. What now?**

**Strong answer:** Find the expensive tests, limit by recent partitions, remove redundant ones, combine tests on one table, run heavy checks daily rather than hourly, and keep the key tests.

**Follow-up: what must never be removed?** Key and reconciliation tests on financial marts.

## Links

- Types of Data Tests
- Unit and Integration Testing for Pipelines
