# Data Quality Dimensions

## Summary

Dimensions give names to **how data can be wrong**: completeness, uniqueness, validity, accuracy, consistency, timeliness and integrity. Each needs its own kind of test.

## Key Concepts

| Dimension | Question | Example test |
|---|---|---|
| Completeness | Is anything missing? | Null share, row count |
| Uniqueness | Are there duplicates? | Unique key |
| Validity | Does it follow rules? | Pattern, range, allowed values |
| Accuracy | Is it true in the real world? | Compare with trusted source |
| Consistency | Do copies agree? | Totals across systems |
| Timeliness | Is it recent enough? | Freshness |
| Integrity | Do references exist? | Foreign key check |

- Valid is not the same as accurate: a valid date can be the wrong date
- Each dimension becomes a measured percentage with a threshold

## Deep Dive

**Why use dimensions at all**

"The data is bad" cannot be acted on. "Email completeness fell from 99 to 80 percent since Tuesday" can. Dimensions turn a vague complaint into a measurable property with a test and an owner. They also make a checklist: when you design tests for a new table, walk through the dimensions and ask which ones matter for its use.

**Completeness in detail**

Three levels. Column: share of non-null values, and non-placeholder values. Row: all expected records present, for example every store sent its file. Dataset: all partitions present for the period. A table can be 100 percent complete at column level while a whole day is missing. Also decide whether null is allowed: a cancelled order may legitimately have no delivery date.

**Uniqueness and grain**

Every table should state its grain: one row per order line, per customer per day. Uniqueness tests the grain on the key columns together. Duplicates usually come from at-least-once ingestion, a join to a table that is not unique on its key (fan-out), or a re-run that appended instead of replaced. A fan-out join silently multiplies revenue: this is the most expensive common bug in analytics.

**Validity**

Type, format, range, allowed values, and rules across columns: end date after start date, total equals quantity times price. Validity is checkable without outside knowledge, which makes it cheap. But it only proves data is possible, not that it is true.

**Accuracy**

Does the value match reality? You need a reference: a trusted system, a physical count, a sample checked by people, or a calculation from another route. In practice accuracy is measured by sampling and reconciliation, not by a rule on every row. Say this clearly: many candidates claim to "test accuracy" with a range check.

**Consistency**

The same fact agrees across places: revenue in the warehouse equals revenue in finance, a customer's country is the same in CRM and billing, a status does not move backwards. Inconsistency often reveals two definitions rather than a bug, which is a governance problem solved by a shared metric definition.

**Timeliness**

Two parts: freshness (how old is the newest data) and latency (how long from event to availability). The requirement comes from use: a daily report needs data by 7 o'clock, fraud detection needs seconds.

**Integrity**

References exist: every order has a customer. Warehouses and lakes often do not enforce foreign keys, so you test them. Late-arriving dimensions cause temporary orphans: decide whether to wait, use an "unknown" member, or fail.

**Other names you may hear**

Conformity (follows a standard format), precision (enough detail, such as decimals or time resolution), coverage, and reasonableness. Frameworks differ in names. What matters is that each property maps to a check.

**From dimension to service level**

For a data product, agree per dimension a metric and target: "99.5 percent of orders have a valid customer within 1 hour". Then the score over time becomes a service level indicator, and missing it uses the error budget. This links data quality to the same practices as site reliability.

**Fan-out: duplicates created by a join**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 100.0), (2, 50.0)) AS t(order_id, amount);
CREATE TABLE addresses AS SELECT * FROM (VALUES (1, 'home'), (1, 'work'), (2, 'home')) AS t(order_id, kind);
SELECT SUM(o.amount) AS revenue FROM orders o JOIN addresses a USING (order_id);
```

**Result:** 250.0 instead of 150.0. The address table is not unique on order_id.

**Valid but not accurate**

```python
from datetime import date

birth = date(2001, 1, 1)
valid = date(1900, 1, 1) <= birth <= date.today()
share_jan_first = 0.31
print(valid, share_jan_first > 0.05)
```

**Output:** True True. Each date is valid, but 31 percent on 1 January shows a default value.

## AWS and GCP

| Dimension | AWS Glue Data Quality (DQDL) | GCP Knowledge Catalog |
|---|---|---|
| Completeness | Completeness rule | Non-null expectation |
| Uniqueness | Uniqueness rule | Uniqueness expectation |
| Validity | ColumnValues rule | Range, set, regex expectations |

## Examples

**SQL: score several dimensions**

```sql
CREATE TABLE customers AS SELECT * FROM (VALUES (1, 'ana@example.com', 'PT'), (2, NULL, 'PT'), (2, 'rui@example', 'XX'), (4, 'eva@example.com', 'ES')) AS t(id, email, country);
SELECT ROUND(COUNT(email) * 100.0 / COUNT(*), 1) AS completeness, ROUND(COUNT(DISTINCT id) * 100.0 / COUNT(*), 1) AS uniqueness, ROUND(AVG(CASE WHEN regexp_full_match(email, '[^@ ]+@[^@ ]+\.[a-z]+') THEN 100.0 ELSE 0 END), 1) AS valid_email, ROUND(AVG(CASE WHEN country IN ('PT', 'ES', 'FR') THEN 100.0 ELSE 0 END), 1) AS valid_country FROM customers;
```

**Result:** completeness 75.0, uniqueness 75.0, valid_email 50.0, valid_country 75.0. The null email counts as invalid here.

**SQL: integrity (orphans)**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES (10, 1), (11, 3), (12, 4)) AS t(order_id, customer_id);
SELECT o.order_id FROM orders o LEFT JOIN customers c ON o.customer_id = c.id WHERE c.id IS NULL;
```

**Result:** order 11 points to a missing customer

**Python: dimension scores against thresholds**

```python
scores = {"completeness": 99.2, "uniqueness": 100.0, "validity": 97.5}
limits = {"completeness": 99.0, "uniqueness": 100.0, "validity": 98.0}
print([d for d in scores if scores[d] < limits[d]])
```

**Output:** ['validity']

## Common Pitfalls

- Measuring only nulls
- Treating validity as accuracy
- One threshold for all columns
- Dimensions without business meaning

## Interview Questions

**1. Name the main dimensions.**

Completeness, uniqueness, validity, accuracy, consistency, timeliness and integrity.

**2. Validity or accuracy?**

Validity follows a rule. Accuracy matches reality and needs a trusted reference.

**3. How do you measure a dimension?**

As a share of rows that pass, compared with an agreed threshold.

## Interview Answers in Depth

**Which dimensions would you test for an orders fact table?**

**Strong answer:** Uniqueness of the order line grain, completeness of keys and amounts, validity of amounts and status, integrity to customer and product, consistency of totals with the source, and timeliness against the report deadline. Accuracy by reconciliation with finance monthly.

**Follow-up: which first?** Grain and freshness: they catch the most damaging and most common errors.

**Revenue doubled overnight. What do you suspect?**

**Strong answer:** A fan-out join or duplicated load. I check uniqueness of the grain and of joined dimension keys, and compare with the source.

**Trap:** assuming the business had a great day without checking.

**How do you measure accuracy?**

**Strong answer:** Against a reference: reconciliation with the system of record, sampling with manual verification, or comparison with an independent calculation. Rules alone measure validity.

## Links

- Types of Data Tests
- Freshness, Volume and Completeness Checks
