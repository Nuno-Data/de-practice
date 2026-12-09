# Tools: Great Expectations, Soda, dbt Tests

## Summary

Three common ways to write data checks: **Great Expectations (Python expectations), Soda (YAML checks) and dbt tests (SQL inside the transformation project)**. Choose by where your logic lives and who writes the checks.

## Key Concepts

| Tool | Style | Strength |
|---|---|---|
| Great Expectations (GX Core) | Python expectation suites | Rich expectation library, data docs |
| Soda | YAML checks, data contracts | Readable checks, many sources |
| dbt tests | YAML generic tests and SQL singular tests | Run with the models, block downstream |
| dbt unit tests | Fixed input and expected output | Test model logic |
| Pandera | DataFrame schemas in Python | pandas and Polars validation |

- Tools change APIs often: check the version's documentation
- Glue Data Quality and Knowledge Catalog are managed options in clouds

## Deep Dive

**dbt tests in depth**

Generic tests (unique, not_null, accepted_values, relationships) are parameterized SQL macros declared in YAML. Singular tests are SQL files that return failing rows. Packages such as dbt-utils and dbt-expectations add many more. Configs: severity (error or warn), warn_if and error_if thresholds, where to limit scope, store_failures to keep failing rows in a table. dbt build runs models and their tests in order, so a failing test skips children. Unit tests (since dbt 1.8) define input rows and expected output for one model. Source freshness checks loaded_at against thresholds. Recent versions put test parameters under arguments: the YAML example on this page ran on dbt 1.12 with DuckDB and found two failures as expected.

**Great Expectations in depth**

GX Core 1.x organizes work as data sources and data assets, batch definitions, expectation suites, validation definitions and checkpoints that run validations and actions such as notifications. Expectations are declarative, for example expect column values to be between, with a mostly parameter for tolerance. Data Docs render results as HTML. Strength: large library and Python integration with pandas, Spark and SQL engines. Weakness: concepts and API changed a lot between major versions, so examples from older blogs often do not work. Name the version you used.

**Soda in depth**

SodaCL is a YAML language of checks: row_count, missing_count, duplicate_count, invalid_percent with valid formats, freshness, schema checks, and user SQL metrics. Soda Core runs checks from the command line or Python against many data sources. Newer Soda versions focus on data contracts defined in YAML, and a commercial cloud adds monitoring and collaboration. Good for teams that want readable checks maintained by analysts.

**Pandera and Pydantic**

Pandera defines DataFrame schemas with column types and checks, validating pandas or Polars in Python pipelines, and integrates with type hints. Pydantic validates records, great for API payloads and events. They fit where data is processed in Python before reaching a warehouse.

**Managed cloud options**

AWS Glue Data Quality uses DQDL rules, can recommend rules from data, and has anomaly detection. Google's Knowledge Catalog data quality scans run rules on BigQuery tables. Databricks has expectations in Lakeflow pipelines and quality monitoring. Fabric and Snowflake have their own data metric features. These reduce setup but tie you to the platform.

**How to choose**

Where does the logic live? If everything is dbt models in the warehouse, dbt tests are natural, because they run with the models and block children. If data is validated in Python before loading, Pydantic or Pandera at the boundary, GX for richer suites. If analysts and stewards maintain rules across many sources, Soda's YAML is readable. If the platform is one cloud with managed pipelines, its native rules may be enough. Many teams combine: contracts at ingestion, dbt tests in transformation, and an observability tool for monitoring.

**What matters more than the tool**

Ownership of failures, severity that blocks the right things, results stored and visible, alerts routed to someone who can act, and tests reviewed like code. A team with simple SQL tests and good process beats a team with a powerful tool and nobody reading results.

**Store failures to investigate**

dbt's store_failures, GX validation results and Soda's failed rows samples keep evidence. Without the failing rows, every investigation starts by rewriting the test as a query.

**Thresholds like warn_if and error_if**

```python
def status(failures, warn_if=0, error_if=100):
    return "error" if failures > error_if else "warn" if failures > warn_if else "pass"

print([status(n) for n in (0, 12, 400)])
```

**Output:** ['pass', 'warn', 'error']. Small problems notify, large ones block.

**A singular test as SQL**

```sql
CREATE TABLE fct_orders AS SELECT * FROM (VALUES (1, 3, 10.0, 30.0), (2, 2, 5.0, 12.0)) AS t(id, qty, price, total);
SELECT id, qty * price AS expected, total FROM fct_orders WHERE ABS(qty * price - total) > 0.01;
```

**Result:** order 2, expected 10.0, total 12.0. In dbt this query in tests/ fails the build.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Managed rules | Glue Data Quality (DQDL) | Knowledge Catalog data quality |
| Open source on cloud | GX or Soda on Glue, EMR, MWAA | GX or Soda on Dataflow, Composer |

## Examples

**SQL: what a dbt generic test compiles to (unique)**

```sql
CREATE TABLE dim_customer AS SELECT * FROM (VALUES (1), (2), (2), (NULL)) AS t(customer_id);
SELECT customer_id, COUNT(*) AS n FROM dim_customer WHERE customer_id IS NOT NULL GROUP BY customer_id HAVING COUNT(*) > 1;
```

**Result:** customer 2 twice. dbt fails the test when this returns rows.

**Python: an expectation in plain Python**

```python
def expect_values_between(rows, col, low, high, mostly=1.0):
    ok = sum(low <= r[col] <= high for r in rows) / len(rows)
    return {"success": ok >= mostly, "observed": round(ok, 2)}

rows = [{"age": a} for a in (25, 40, 130, 33)]
print(expect_values_between(rows, "age", 0, 120), expect_values_between(rows, "age", 0, 120, mostly=0.7))
```

**Output:** {'success': False, 'observed': 0.75} {'success': True, 'observed': 0.75}. The idea behind GX's mostly parameter.

**dbt: tests in YAML (recent versions)**

```text
models:
  - name: dim_customer
    columns:
      - name: customer_id
        data_tests:
          - unique
          - not_null
      - name: country
        data_tests:
          - accepted_values:
              arguments:
                values: ['PT', 'ES', 'FR']
```

**Soda: checks in YAML (SodaCL)**

```text
checks for dim_customer:
  - row_count > 0
  - missing_count(customer_id) = 0
  - duplicate_count(customer_id) = 0
  - freshness(updated_at) < 1d
```

## Common Pitfalls

- Two tools checking the same thing differently
- Thousands of generated checks that nobody owns
- Copying examples from an old API version
- Tests that never run in CI or production

## Interview Questions

**1. dbt tests or Great Expectations?**

dbt tests when transformations are in dbt. GX when checks run in Python pipelines or before data reaches the warehouse.

**2. What is a singular dbt test?**

A SQL file returning failing rows, for rules that generic tests do not cover.

**3. What makes a tool choice good?**

Where it runs, who writes checks, sources supported, alerting, cost and team skills.

## Interview Answers in Depth

**Which data quality tool would you choose?**

**Strong answer:** It depends on where logic and people are. For a dbt warehouse, dbt tests plus a package for richer checks, with store_failures. For Python ingestion, Pydantic or Pandera at the boundary. For broad monitoring, an observability tool or cloud native rules. I would avoid two tools checking the same thing.

**Follow-up: what about cost?** Tests run queries: scope them to new partitions and schedule expensive ones less often.

**Have you used Great Expectations? What was hard?**

**Strong answer:** Be honest about the version. The concepts of data sources, suites and checkpoints take time to set up, and the API changed between versions. Its value is the expectation library and documentation of results.

**Trap:** quoting an old API as current.

**How do you make tests block bad data in dbt?**

**Strong answer:** dbt build with error severity, so failures skip downstream models, and write-audit-publish or blue-green deployment so users keep the last good version.

## Links

- Data Tests and Unit Tests
- Types of Data Tests
