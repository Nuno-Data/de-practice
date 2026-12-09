# Data Profiling

## Summary

Profiling **measures what data actually looks like**: types, nulls, distinct values, ranges, patterns and distributions. It comes before writing rules and before trusting a new source.

## Key Concepts

| Measure | Reveals |
|---|---|
| Null share | Missing data |
| Distinct count | Keys, categories, constant columns |
| Min, max, percentiles | Ranges and outliers |
| Top values | Placeholders such as 'N/A' or 0 |
| Pattern | Formats such as dates or codes |
| Length | Truncation, padding |
| Cross-column | Rules such as end after start |

- Profile a sample first, then the full data for exact results
- Save profiles to compare over time

## Deep Dive

**Why profile before writing rules**

Rules written from documentation describe how data should be. Profiling shows how it is. A source documented as "status: A, C" may contain lowercase codes, blanks and a value nobody knows. If you write accepted values from the document, the first run fails, and people loosen the test to pass. Profile first, then decide with the owner which values are valid.

**What to compute**

Per column: type, null count, distinct count, min and max, mean and percentiles for numbers, length range for text, top values with frequencies, and patterns. Per table: row count, candidate keys (columns where distinct equals rows), and correlations between columns. Per relationship: how many foreign keys match. This takes minutes with DuckDB on files or with SQL on a warehouse.

**Reading the numbers**

Distinct equals rows: candidate key. Distinct equals one: constant column, possibly useless or a default. Very few distinct values in a free text field: a form with defaults. Max string length exactly 255 or 4000: truncation. Many values at round numbers or at the minimum date: placeholders. A numeric column stored as text with commas: locale issue. Percentile 99 far from max: outliers to explain.

**Exact or approximate**

Exact distinct counts on billions of rows are expensive. HyperLogLog gives about 2 percent error with little memory, and is what SUMMARIZE and many warehouses use by default. For a key test you need exact. For exploration approximate is fine. Say which you use, and why.

**Sampling**

Samples are fast, but rare problems hide. A random 1 percent sample of 100 million rows still has a million rows, enough for distributions, but a value occurring 50 times may not appear. Sample by partition to see all periods, and always compute row counts and null counts on full data, since they are cheap.

**Profiling over time**

A single profile is a snapshot. Store profiles each load in a table: column, metric, value, date. Then you can see a null share slowly rising, a new category appearing, or the mean moving. This history is also the input for anomaly detection thresholds. Profiling becomes monitoring when it is repeated and compared.

**Semantic profiling**

Beyond statistics: detect what a column is. Email, phone, IBAN, national ID, IP address. Useful for privacy classification and for choosing validity rules. Patterns plus checksums (such as the IBAN check digits) reduce false positives.

**Cross-column and cross-table**

Functional dependencies: does postcode determine city? Violations show errors or reality being complex. Overlap: what share of customer IDs in orders exist in customers? Before a join in production, profile the match rate: a 60 percent match means a broken key format, for example leading zeros removed by a spreadsheet.

**Tools**

SQL and DuckDB SUMMARIZE, pandas describe, ydata-profiling reports, Great Expectations data assistants, cloud profiling in Glue DataBrew or Knowledge Catalog. The tool matters less than reading the output with someone who knows the business.

**Candidate keys from a profile**

```sql
CREATE TABLE t AS SELECT range AS id, range % 50 AS store, range // 2 AS ticket FROM range(1000);
SELECT COUNT(*) AS n, COUNT(DISTINCT id) AS id_d, COUNT(DISTINCT store) AS store_d, COUNT(DISTINCT ticket) AS ticket_d, COUNT(DISTINCT (store, ticket)) AS pair_d FROM t;
```

**Result:** 1000 rows: id 1000 (key), store 50, ticket 500, store plus ticket 1000 (also a key)

**Join match rate reveals a format problem**

```python
customers = {"00123", "00456", "00789"}
orders = ["123", "456", "00789", "999"]
raw = sum(o in customers for o in orders) / len(orders)
fixed = sum(o.zfill(5) in customers for o in orders) / len(orders)
print(raw, fixed)
```

**Output:** 0.25 0.75. Leading zeros were lost, and one order still has an unknown customer.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Profiling | Glue DataBrew profile jobs | Knowledge Catalog data profiling |
| Ad hoc SQL | Athena | BigQuery |

## Examples

**SQL: profile with SUMMARIZE**

```sql
CREATE TABLE src AS SELECT range AS id, CASE WHEN range % 10 = 0 THEN NULL ELSE range % 7 END AS score, CASE WHEN range % 3 = 0 THEN 'N/A' ELSE 'ok' END AS status FROM range(100);
SELECT column_name, approx_unique, null_percentage FROM (SUMMARIZE src) ORDER BY column_name;
```

**Result:** id about 100 distinct, score 7 distinct with 10 percent null, status 2 distinct with 0 percent null. Distinct counts are approximate.

**SQL: hidden placeholders**

```sql
SELECT status, COUNT(*) AS n FROM src GROUP BY status ORDER BY n DESC;
```

**Result:** ok 66, N/A 34. 'N/A' is a missing value that a null check cannot see.

**Python: value patterns**

```python
import re
from collections import Counter

codes = ["PT-1234", "PT-9876", "pt1234", "ES-0001", "1234"]
print(Counter(re.sub(r"[A-Z]", "A", re.sub(r"[a-z]", "a", re.sub(r"\d", "9", c))) for c in codes))
```

**Output:** Counter({'AA-9999': 3, 'aa9999': 1, '9999': 1})

## Common Pitfalls

- Writing rules before looking at the data
- Profiling only a small, unrepresentative sample
- Trusting null counts while placeholders hide gaps
- Profiling once and never again

## Interview Questions

**1. What do you look at first in a new source?**

Row count, keys, nulls, distinct values, ranges, top values and patterns.

**2. Why save profiles?**

To see drift over time and to set thresholds from history.

**3. What is a placeholder value?**

A value such as 'N/A', 0 or 1900-01-01 that means missing.

## Interview Answers in Depth

**You receive a new source with no documentation. What do you do?**

**Strong answer:** Profile it: row counts, candidate keys, nulls, distinct values, ranges, patterns, top values, match rates to existing tables. Then I meet the owner with the findings and agree on meanings and rules, and turn them into tests and a contract.

**Follow-up: how long does that take?** Hours, not weeks. It saves much more in avoided rework.

**Your null check passes but users say values are missing. Why?**

**Strong answer:** Placeholders such as empty strings, 'N/A', 0 or 1900-01-01. I profile top values and add those to the completeness rule.

**Exact or approximate distinct counts?**

**Strong answer:** Approximate for exploration and monitoring at scale, exact for key and uniqueness tests.

**Trap:** using an approximate count to prove a key is unique.

## Links

- Anomaly Detection
- Polars, DuckDB and PyArrow
