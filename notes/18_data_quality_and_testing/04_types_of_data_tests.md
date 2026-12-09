# Types of Data Tests

## Summary

Data tests check **the data itself**, while code tests check **the logic**. A complete strategy combines schema, row, aggregate, relationship, freshness and reconciliation tests.

## Key Concepts

| Test type | Checks | Example |
|---|---|---|
| Schema | Columns and types | amount is DECIMAL |
| Row-level | Each row follows a rule | amount >= 0 |
| Uniqueness | One row per key | order_id unique |
| Relationship | References exist | customer_id in customers |
| Aggregate | Totals and counts | daily rows within range |
| Freshness | Recency | loaded within 2 hours |
| Reconciliation | Matches source | counts and sums equal |
| Unit test | Transformation logic on fixed input | discount computed right |

- Severity: error blocks, warn notifies
- Each test answers: what is wrong, how many rows, who acts

## Deep Dive

**Tests that return failing rows**

The most practical convention: a test is a query that returns rows that break a rule. Zero rows means pass. dbt, many custom frameworks and assertion tools follow it. It is easy to read, easy to debug (the failing rows are the evidence), and easy to store: you can save failures to a table for investigation. When designing, write the query that finds bad rows, not the one that finds good ones.

**Choosing tests by layer**

Raw or bronze: schema, freshness, volume, and non-null keys. Do not fail on business rules here, because you want raw data stored even if it is bad. Staging or silver: types, accepted values, uniqueness after deduplication, relationships. Marts or gold: grain, business rules, reconciliation to sources, metric ranges. Tests at each layer catch errors that the layer introduced or that matter for its users.

**Blocking or warning**

A blocking test stops downstream models or publishing, so consumers keep yesterday's good data instead of today's bad data. This is usually preferable: stale but correct beats fresh but wrong, for most uses. A warning notifies without stopping. Rules for choosing: block when wrong data causes money, legal or trust damage. Warn when the rule is new, uncertain or the impact small. Thresholds help: warn above 10 failing rows, error above 1,000.

**Write-audit-publish**

A pattern for blocking cleanly. Write new data to a hidden branch, staging table or Iceberg branch. Audit with tests. Publish by swapping, merging or fast-forwarding only if tests pass. Users never see bad data, and a failed audit leaves the old version in place. Many teams name this as their main quality architecture.

**Aggregate tests**

Row tests miss problems where each row is fine but the set is wrong: a missing day, a doubled file, revenue 40 percent lower than usual. Aggregate tests check counts, sums and distributions, often against history. They are the bridge to anomaly detection.

**Cross-system tests**

Reconciliation with the source, consistency between two marts that should agree, and referential checks between domains. These are more expensive but catch the problems that users notice most, because users compare numbers across systems.

**Unit tests for logic**

A data test on production data only tells you today's data passed. It does not prove the logic handles nulls, ties or leap years. Unit tests with fixed input and expected output do. dbt unit tests, pytest on transformation functions, and SQL tests on DuckDB fixtures cover this. Run them in CI on every pull request, before any data exists.

**Test cost**

Every test costs compute and attention. A uniqueness test on a 10 billion row table each hour can cost more than the pipeline. Limit by partition (test only new data), sample for expensive checks, and remove tests that never fail and protect nothing important. On the other hand, tests that fail often and are ignored teach people to ignore all alerts. Review test results monthly.

**Testing the tests**

A test that can never fail is useless: for example a uniqueness test on a column that the model already deduplicates, or a filter that excludes all rows. Mutation thinking helps: insert a bad row in a fixture and check the test catches it.

**Write, audit, publish**

```sql
CREATE TABLE prod AS SELECT * FROM (VALUES (1, 10.0), (2, 20.0)) AS t(id, amount);
CREATE TABLE staging AS SELECT * FROM (VALUES (1, 10.0), (2, 20.0), (3, -4.0)) AS t(id, amount);
CREATE TABLE audit AS SELECT COUNT(*) AS failures FROM staging WHERE amount < 0;
INSERT INTO prod SELECT * FROM staging WHERE (SELECT failures FROM audit) = 0 AND id NOT IN (SELECT id FROM prod);
SELECT (SELECT failures FROM audit) AS failures, COUNT(*) AS prod_rows FROM prod;
```

**Result:** 1 failure, production still has 2 rows. The bad batch was not published.

**A test that cannot fail**

```python
rows = [{"id": 1}, {"id": 1}]
deduped = list({r["id"]: r for r in rows}.values())
print(len(deduped) == len({r["id"] for r in deduped}), len(rows) == len({r["id"] for r in rows}))
```

**Output:** True False. Testing after deduplication always passes. Test the input or the grain upstream.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Rules on tables | Glue Data Quality | Knowledge Catalog data quality |
| SQL assertions | Redshift or Athena queries | BigQuery ASSERT, Dataform assertions |

## Examples

**SQL: a test returns failing rows**

```sql
CREATE TABLE payments AS SELECT * FROM (VALUES (1, 50.0, 'card'), (2, -5.0, 'card'), (3, 20.0, 'cash'), (3, 20.0, 'cash')) AS t(id, amount, method);
SELECT 'negative_amount' AS test, COUNT(*) AS failures FROM payments WHERE amount < 0 UNION ALL SELECT 'duplicate_id', COUNT(*) FROM (SELECT id FROM payments GROUP BY id HAVING COUNT(*) > 1) ORDER BY test;
```

**Result:** duplicate_id 1, negative_amount 1. Zero rows means pass.

**Python: severity decides the action**

```python
results = [("unique_id", "error", 0), ("amount_positive", "error", 1), ("method_known", "warn", 3)]
blocking = [n for n, sev, fails in results if sev == "error" and fails]
warnings = [n for n, sev, fails in results if sev == "warn" and fails]
print(blocking, warnings)
```

**Output:** ['amount_positive'] ['method_known']

**pytest: unit test for a transformation**

```python
def net(amount, discount_pct):
    return round(amount * (1 - discount_pct / 100), 2)

def test_net():
    assert net(100, 15) == 85.0
    assert net(19.99, 0) == 19.99
```

**Result:** 1 passed

## Common Pitfalls

- Only not-null and unique tests
- Tests that pass on empty tables
- All tests set to warn, so nothing blocks
- No owner for failures

## Interview Questions

**1. Data test or unit test?**

A data test checks real data. A unit test checks logic on fixed input.

**2. Which tests for a fact table?**

Unique grain, not-null keys, relationships, valid measures, freshness, volume and reconciliation.

**3. Error or warn?**

Error when bad data would cause harm. Warn when a person should look but publishing is safe.

## Interview Answers in Depth

**What tests would you put on a new dbt model?**

**Strong answer:** Unique and not null on the grain key, relationships to dimensions, accepted values on status, range checks on amounts, a row count or freshness check on its source, and a unit test for the tricky logic. Critical models get reconciliation and a blocking severity.

**Follow-up: how do you avoid too many tests?** Tier the models and review tests that never fail or always fail.

**Should a failing test stop the pipeline?**

**Strong answer:** For important data yes, through write-audit-publish, so users keep the last good version. For low-impact rules a warning is enough.

**Trap:** stopping raw ingestion for business rules, which loses data you need to investigate.

**What is the difference between a data test and a unit test?**

**Strong answer:** A data test checks real data each run. A unit test checks the code with fixed input in CI. You need both: unit tests prevent logic bugs, data tests catch bad input.

## Links

- Data Tests and Unit Tests
- Unit and Integration Testing for Pipelines
