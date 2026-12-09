# Why Data Quality Matters

## Summary

Data quality is **fitness for a use**. Bad data leads to wrong decisions, lost money, broken trust and legal risk, and it is cheapest to stop near the source.

## Key Concepts

| Idea | Meaning |
|---|---|
| Fitness for use | Good enough for a named decision or product |
| Cost of late detection | Grows with each step the error travels |
| Trust | Users stop using data after a few visible errors |
| Ownership | Someone accountable for each data product |
| Quality gate | A check that blocks bad data from publishing |

- Quality is measured, not assumed
- Not every table needs the same strictness

## Deep Dive

**Quality is relative to a decision**

The same table can be good for one use and bad for another. Web sessions with 2 percent duplicates are fine for a trend chart and wrong for billing advertisers. So the first question is never "is the data good?" but "good enough for what, decided by whom?". Interviewers listen for this framing: it shows you think about users and not only about pipelines.

**Why errors grow downstream**

A wrong value at the source is one row to fix. After the pipeline it sits in staging, three marts, a cache, a model's training set and an exported file. Each copy needs a backfill, and each consumer may already have acted on it. A wrong discount price published to a shop for two hours means orders that must be honored or cancelled. The cost does not grow because the bytes changed, but because decisions and copies were made. That is why checks near the source and gates before publishing give the best return.

**Trust is lost faster than it is won**

Users who see a wrong number in a board meeting stop trusting the whole platform, and start keeping their own spreadsheets. Shadow data then multiplies, and the platform's cost stays while its value falls. Visible quality work, such as a status page per data product with freshness and test results, rebuilds trust because users see problems before they find them.

**Where bad data comes from**

Sources change without notice: a field becomes optional, a code list grows, units change from euros to cents. People type wrong values. Pipelines have bugs: a join that duplicates rows, a time zone error, a filter that drops late data. Infrastructure fails halfway: a partial load that looks complete. Definitions drift: two teams calculate "active customer" differently. Most incidents in practice are source changes and partial loads, not exotic bugs.

**Prevention, detection, recovery**

Prevention: contracts with producers, validation at ingestion, code review, unit tests. Detection: data tests, freshness and volume monitors, anomaly detection, user reports. Recovery: idempotent pipelines that can be rerun, table history to restore, backfill tooling, communication. A mature team invests in all three. A team with only detection fixes the same thing every week.

**Making the business case**

Engineers often fail to get time for quality work because they argue with technology. Argue with incidents instead: hours lost, wrong invoices, a delayed regulatory report, analysts' time spent checking numbers. Even a rough estimate, such as five incidents a month at ten hours each, makes the value of a week of test work clear. Track time to detect and time to resolve to show improvement.

**Tiers of strictness**

Not all data deserves the same effort. Tier 1: finance, regulatory, customer-facing, with contracts, blocking tests, reconciliation and on-call. Tier 2: internal decisions, with standard tests and alerts during working hours. Tier 3: exploration, best effort. Writing the tier on each data product prevents both neglect and gold-plating.

**Quality as part of the definition of done**

A model is not done when it runs, but when it has an owner, a description, key tests, freshness expectations and a known consumer. Putting this into the pull request template and CI is how quality stops depending on individual discipline.

**Cost of detection time**

```python
errors_per_day, cost_per_error_hour = 3, 40
for hours_to_detect in (1, 8, 48):
    print(hours_to_detect, errors_per_day * cost_per_error_hour * hours_to_detect)
```

**Output:** 1 120, 8 960, 48 5760. Invented costs: earlier detection pays directly.

**A partial load that looks fine**

```sql
CREATE TABLE loaded AS SELECT * FROM (VALUES ('PT', 4000), ('ES', 3900)) AS t(country, orders);
CREATE TABLE expected AS SELECT * FROM (VALUES ('PT'), ('ES'), ('FR')) AS t(country);
SELECT e.country FROM expected e LEFT JOIN loaded l USING (country) WHERE l.country IS NULL;
```

**Result:** FR. The job succeeded, but one country's file never arrived.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Rule checks | Glue Data Quality | Knowledge Catalog data quality scans |
| Profiling | Glue DataBrew | Knowledge Catalog data profiling |
| Alerts | CloudWatch, EventBridge | Cloud Monitoring, Pub/Sub |

## Examples

**Python: cost of an error by stage (illustrative)**

```python
stages = ["source", "pipeline", "warehouse", "dashboard", "decision"]
print({stage: 10 ** i for i, stage in enumerate(stages)})
```

**Output:** 1, 10, 100, 1000 and 10000 units. An illustrative rule of thumb, not a measured law.

**SQL: one bad row changes a key number**

```sql
CREATE TABLE sales AS SELECT * FROM (VALUES (1, 100.0), (2, 120.0), (3, 12000.0)) AS t(id, amount);
SELECT AVG(amount) AS mean, MEDIAN(amount) AS median FROM sales;
```

**Result:** mean 4073.33, median 120. One amount entered in cents instead of euros.

**Python: a quality gate**

```python
checks = {"no_null_ids": True, "row_count_ok": True, "fresh": False}
print("publish" if all(checks.values()) else "block: " + ", ".join(k for k, ok in checks.items() if not ok))
```

**Output:** block: fresh

## Common Pitfalls

- Fixing the dashboard instead of the cause
- Checks that nobody reads
- Same strict rules for every table
- No owner for a broken dataset

## Interview Questions

**1. Why does data quality matter?**

Decisions, money, compliance and trust depend on it, and errors become more expensive downstream.

**2. Who owns data quality?**

The producer for the source data, the data product owner for the result, and engineers for the checks.

**3. Where should you check?**

At ingestion, after transformation and before publishing, with more checks on critical data.

## Interview Answers in Depth

**How would you convince a team to invest in data quality?**

**Strong answer:** With their own incidents: list the last months' data problems with time spent and business impact, show where earlier checks would have stopped them, and propose a small first step on the most important data product. Then measure time to detect and number of incidents.

**Follow-up: what is the first step?** Freshness, volume and key tests on tier 1 tables, with owners and alerts that someone acts on.

**Tell me about a data quality problem you solved.**

**Strong answer:** Use STAR: the situation and impact, what I did to find the cause, how I fixed the data and the pipeline, and which test or contract now prevents it. End with a measured result.

**Trap:** describing only the fix and not the prevention.

**Is 100 percent quality the goal?**

**Strong answer:** No. The goal is quality that fits each use at a reasonable cost. I set thresholds per data product with its users.

## Links

- Data Quality Dimensions
- Source Systems and Data Contracts
