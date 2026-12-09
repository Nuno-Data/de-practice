# Reconciliation and Source-to-Target Checks

## Summary

Reconciliation proves that **the target matches the source**: counts, sums, keys and sometimes every row. It is required for migrations, financial data and CDC pipelines.

## Key Concepts

| Level | Compares | Cost |
|---|---|---|
| Count | Number of rows | Low |
| Aggregate | Sums, min, max by group | Low |
| Key | Which keys exist on each side | Medium |
| Row hash | Content of each row | Higher |
| Full compare | Every column, every row | Highest |

- Compare the same scope: same time window, filters and cut-off
- Allow for expected differences, such as rows still in flight
- Store results to prove control to auditors

## Deep Dive

**Why it is the strongest proof**

Tests check rules you thought of. Reconciliation checks the result against the truth you copied from. If counts, sums and keys match between source and target, whole classes of errors are excluded at once: lost rows, duplicates, wrong transformations of measures, truncated loads. Auditors and finance teams ask for reconciliation evidence by name.

**Defining the same scope**

Most false differences come from comparing different things. Source has rows being written now. Target was loaded at 02:00. Source counts cancelled orders, target excludes them. Time zones shift rows between days. Before comparing, fix the cut-off (a timestamp or a log position), apply the same filters on both sides, and compare by the same business date. Write the scope in the reconciliation output.

**Layers of comparison**

Start cheap and narrow: total count, then counts and sums by day or partition. Where a partition differs, compare keys. Where keys match but values differ, compare row hashes. Only for small or critical tables compare every column. This drill-down keeps cost low on billions of rows, because only the bad partitions get expensive checks.

**Hashing rows correctly**

Normalize before hashing on both sides: same column order, same type formatting (decimals with fixed scale, timestamps in UTC with fixed format), explicit null marker different from empty string, trimmed strings if that is the rule. Use a separator that cannot appear in values, or hash a structured encoding. Different engines format floats differently, so cast to decimal or round. An aggregated hash per partition (such as a sum of row hashes as integers, or XOR) gives one value to compare per partition. It is much harder to fool than a count, but compare keys when it differs.

**Expected differences**

CDC pipelines lag by seconds, so recent changes differ. Deleted rows may be soft deleted in target. Transformations change granularity. Express these as rules: tolerance for the last N minutes, mapping of statuses, or reconciliation at a level where both sides agree. Track unexplained differences to zero.

**Financial reconciliation**

Money uses exact decimals, never floats. Totals must match to the cent, and the reconciliation must sum both debit and credit or positive and negative separately, because opposing errors cancel in a net total. Store each run's result as evidence: date, scope, counts, sums, differences, who approved.

**Migrations**

When moving from one platform to another, run both in parallel for a period. Reconcile every table daily with the layered approach, plus query-level comparisons: run the top reports on both and compare results. Define acceptance criteria before starting: zero unexplained differences for tier 1, below a threshold for others. Only then switch users.

**Tools**

Simple SQL on both sides works and is transparent. Data diff tools compare across databases by hashing segments. Cloud tools: AWS DMS validation for migrations, Google's open source Data Validation Tool. dbt packages such as audit helper compare relations. Whatever the tool, keep results in a table.

**Cost and frequency**

Full comparisons of large tables are expensive and may load the source. Run count and sum checks each load, key checks daily, full hash checks weekly or after incidents. Read the source from a replica or snapshot.

**Opposite errors cancel in a net total**

```sql
CREATE TABLE src AS SELECT * FROM (VALUES (1, 100.00), (2, -100.00), (3, 50.00)) AS t(id, amount);
CREATE TABLE tgt AS SELECT * FROM (VALUES (1, 100.00), (3, 50.00), (4, -100.00)) AS t(id, amount);
SELECT (SELECT SUM(amount) FROM src) = (SELECT SUM(amount) FROM tgt) AS net_equal, (SELECT COUNT(*) FROM src) = (SELECT COUNT(*) FROM tgt) AS count_equal, (SELECT COUNT(*) FROM src FULL JOIN tgt USING (id) WHERE src.id IS NULL OR tgt.id IS NULL) AS key_differences;
```

**Result:** net equal true, count equal true, 2 key differences. Only the key comparison finds the problem.

**Normalize before hashing**

```python
import hashlib
from decimal import Decimal

def h(row):
    norm = ["\\N" if v is None else str(Decimal(str(v)).quantize(Decimal("0.01"))) if isinstance(v, float) else str(v).strip() for v in row]
    return hashlib.md5("\x1f".join(norm).encode()).hexdigest()[:8]

print(h((1, 10.5, "Ana ")) == h((1, 10.50, "Ana")), h((1, None, "")) == h((1, "", "")))
```

**Output:** True False. Same values with different formatting match, while null and empty stay different.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Database migration validation | DMS data validation | Data Validation Tool (open source) |
| Query both sides | Athena federated query | BigQuery federated query |

## Examples

**SQL: counts and sums by day**

```sql
CREATE TABLE src AS SELECT * FROM (VALUES ('2026-12-01', 1, 10.0), ('2026-12-01', 2, 20.0), ('2026-12-02', 3, 5.0)) AS t(day, id, amount);
CREATE TABLE tgt AS SELECT * FROM (VALUES ('2026-12-01', 1, 10.0), ('2026-12-01', 2, 20.0), ('2026-12-02', 3, 50.0)) AS t(day, id, amount);
SELECT s.day, s.n, t.n AS tn, s.total, t.total AS ttotal FROM (SELECT day, COUNT(*) n, SUM(amount) total FROM src GROUP BY day) s JOIN (SELECT day, COUNT(*) n, SUM(amount) total FROM tgt GROUP BY day) t USING (day) WHERE s.n <> t.n OR s.total <> t.total;
```

**Result:** 2026-12-02, counts 1 and 1, totals 5 and 50. Counts alone would pass.

**SQL: keys missing on either side**

```sql
CREATE TABLE a AS SELECT * FROM (VALUES (1), (2), (3)) t(id);
CREATE TABLE b AS SELECT * FROM (VALUES (2), (3), (4)) t(id);
SELECT COALESCE(a.id, b.id) AS id, CASE WHEN b.id IS NULL THEN 'missing in target' ELSE 'extra in target' END AS issue FROM a FULL JOIN b ON a.id = b.id WHERE a.id IS NULL OR b.id IS NULL ORDER BY id;
```

**Result:** 1 missing in target, 4 extra in target

**Python: row hashes**

```python
import hashlib

def row_hash(row):
    return hashlib.sha256("|".join("" if v is None else str(v) for v in row).encode()).hexdigest()[:8]

src = {1: (1, "Ana", 10.0), 2: (2, "Rui", 20.0)}
tgt = {1: (1, "Ana", 10.0), 2: (2, "Rui", 21.0)}
print([k for k in src if row_hash(src[k]) != row_hash(tgt[k])])
```

**Output:** [2]

## Common Pitfalls

- Comparing different time windows
- Counts only, never sums or keys
- Floating point totals compared exactly
- Hashes that treat null and empty text the same without knowing

## Interview Questions

**1. How do you prove a migration is complete?**

Counts, sums by group, key comparison, sample or full row hashes, all on the same cut-off, with stored results.

**2. Why are counts not enough?**

Values can be wrong while counts match, and missing and extra rows can cancel out.

**3. How do you reconcile billions of rows?**

Aggregate by partition first, then drill into partitions that differ with hashes.

## Interview Answers in Depth

**How would you validate a migration of 500 tables?**

**Strong answer:** Fix a cut-off, then for each table counts and sums by partition on both sides, drill into differing partitions with key and hash comparisons, compare top reports, and store results. Acceptance criteria per tier agreed before. Run in parallel until differences are explained, then switch.

**Follow-up: how do you handle different float formats?** Cast to decimals with fixed scale before comparing or hashing.

**Counts match. Is the load correct?**

**Strong answer:** Not necessarily. Missing and extra rows can cancel and values can be wrong. I also compare sums per group and keys.

**Trap:** declaring success on matching counts.

**How do you reconcile a CDC pipeline that is always moving?**

**Strong answer:** Compare at a known log position or timestamp, exclude the last minutes, or compare a snapshot of source with target at the same position.

## Links

- Change Data Capture
- CDC Pipelines
