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

## Links

- Types of Data Tests
- Unit and Integration Testing for Pipelines
