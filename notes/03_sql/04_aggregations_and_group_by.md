# Aggregations and GROUP BY

## Summary

Aggregation turns many rows into summary values. **GROUP BY** defines the grain of the result.

## Key Concepts

| Function | Meaning |
|---|---|
| COUNT(*) | All rows |
| COUNT(column) | Non-null values |
| COUNT(DISTINCT column) | Distinct non-null values |
| SUM, AVG | Total, average |
| MIN, MAX | Smallest, largest |

- Aggregates generally ignore nulls, except COUNT(*)
- HAVING filters groups
- ROLLUP, CUBE and GROUPING SETS calculate several grouping levels in supporting databases

## Deep Dive

**Aggregation changes the meaning of a row**

Before GROUP BY, one row might mean an order line. After GROUP BY city, one row means a city. Once you lose the detail you cannot get it back, so the first question is always what one row should mean in the result. Most wrong reports are correct arithmetic at the wrong grain.

**Why some measures add up and others do not**

Sales amounts can be added across days, products and stores. Distinct customers cannot. If 100 people bought on Monday and 100 on Tuesday, the two-day total lies anywhere between 100 and 200, depending on overlap. Averages and ratios have the same problem. Sums and counts can be stored at a fine grain and rolled up later. Distinct counts and medians cannot be rolled up from their results, so either keep the detail or store a mergeable sketch that gives an approximate answer.

**Nulls in aggregates**

COUNT(*) counts rows. COUNT(x) counts rows where x is not null. SUM and AVG ignore nulls. So AVG(x) is SUM(x) divided by COUNT(x), not by COUNT(*). If null means zero, AVG is wrong until you replace it. If null means unknown, replacing it with zero is wrong. The business must say which. Also, SUM over no rows is null, not zero, which surprises dashboards.

**Nulls in GROUP BY**

GROUP BY treats all nulls as one group, even though null = null is not true. That is useful for reports, but it can hide a data problem: a large null group often means a failed join.

**How the engine aggregates**

A hash aggregate keeps one entry per group in memory and updates it for each row, so memory depends on the number of groups rather than the number of rows. A sort aggregate sorts first, then reads group after group, which helps when the data is already ordered. Grouping 10 billion rows by country is easy. Grouping them by user may need a lot of memory, because there are so many groups.

In a distributed engine, each worker first aggregates its own rows, then sends partial results to be combined. This reduces traffic enormously when groups are few. It barely helps when almost every row is its own group. COUNT(DISTINCT) is expensive for a related reason: the same value may be on several workers, so values must be brought together before they can be counted once.

**Approximate answers**

Algorithms such as HyperLogLog estimate distinct counts with a small, fixed amount of memory and a small expected error. For a trend on a dashboard that is often the right choice. For billing it is not. Say which one you are using.

**Conditional aggregation**

SUM(CASE WHEN status = 'paid' THEN total ELSE 0 END) computes several measures in a single pass over the data. This replaces several joined subqueries and is usually both faster and clearer. Be careful with averages: AVG(CASE WHEN ... THEN x END) without ELSE averages only the matching rows, while ELSE 0 includes zeros for the others.

**Ratios: always divide totals**

The average of daily conversion rates gives a quiet Sunday the same weight as a busy Friday. Sum the orders and the visits, then divide. Watch for integer division, which some databases truncate, and protect the denominator with NULLIF.

**Simpson's paradox, in one example**

Campaign A can have a better rate than B for mobile and for desktop, yet a worse rate overall, if A was shown mostly to the group that converts poorly. The arithmetic is right. The mix is different. When an aggregate surprises you, split it by the variable that may differ.

**Distinct counts do not add up**

```sql
CREATE TABLE visits AS SELECT * FROM (VALUES ('Mon', 1), ('Mon', 2), ('Tue', 2), ('Tue', 3)) AS t(day, customer_id);

SELECT SUM(n) AS wrong_total FROM (SELECT day, COUNT(DISTINCT customer_id) AS n FROM visits GROUP BY day) AS x;

SELECT COUNT(DISTINCT customer_id) AS correct_total FROM visits;
```

**Result:** 4, then 3, because customer 2 came on both days.

## AWS and GCP

| Feature | AWS Redshift | GCP BigQuery |
|---|---|---|
| ROLLUP | Supported | Supported |
| Approximate distinct | APPROXIMATE COUNT(DISTINCT x) | APPROX_COUNT_DISTINCT(x) |
| Combine text | LISTAGG | STRING_AGG |

## Examples

**Compare counts**

```sql
CREATE TABLE sales (sale_id INTEGER, city TEXT, customer_id INTEGER, amount REAL);
INSERT INTO sales VALUES
    (1, 'Porto', 1, 50), (2, 'Porto', 1, 30), (3, 'Lisbon', 2, 20), (4, 'Lisbon', NULL, 10);
SELECT COUNT(*), COUNT(customer_id), COUNT(DISTINCT customer_id) FROM sales;
```

**Result:** 4, 3, 2

**Group and filter**

```sql
SELECT city, COUNT(*) AS sales, SUM(amount) AS revenue, AVG(amount) AS average
FROM sales GROUP BY city HAVING SUM(amount) >= 50;
```

**Result:** Porto, 2 sales, 80 revenue, 40 average

**Conditional aggregation**

```sql
SELECT city,
    SUM(CASE WHEN amount >= 25 THEN 1 ELSE 0 END) AS large_sales,
    SUM(CASE WHEN amount < 25 THEN 1 ELSE 0 END) AS small_sales
FROM sales GROUP BY city ORDER BY city;
```

**Result:** Lisbon 0 and 2, Porto 2 and 0

**Create a total row portably**

```sql
SELECT city, SUM(amount) AS revenue FROM sales GROUP BY city
UNION ALL
SELECT 'All cities', SUM(amount) FROM sales
ORDER BY revenue;
```

**Result:** Lisbon 30, Porto 80, All cities 110

**ROLLUP (PostgreSQL, SQL Server, Snowflake and others)**

```text
SELECT city, SUM(amount) AS revenue
FROM sales
GROUP BY ROLLUP (city);
```

**Weighted average**

```sql
CREATE TABLE prices (price REAL, quantity INTEGER);
INSERT INTO prices VALUES (10, 1), (20, 9);
SELECT AVG(price), SUM(price * quantity) / SUM(quantity) FROM prices;
```

**Result:** simple average 15, weighted average 19

## Common Pitfalls

- Using COUNT(column) when counting rows
- Selecting a non-grouped column
- Averaging averages without weights
- Forgetting that SUM over no rows returns NULL

## Interview Questions

**1. COUNT(*) or COUNT(column)?**

COUNT(*) counts rows. COUNT(column) counts non-null values.

**2. How do you pivot categories?**

Use conditional aggregation or a platform PIVOT feature.

**3. How do you calculate a correct overall rate?**

Sum the numerators and divide by the sum of the denominators.

## Interview Answers in Depth

**What is the difference between COUNT(*), COUNT(1) and COUNT(column)?**

**Strong answer:** COUNT(*) and COUNT(1) count rows, and modern optimizers normally treat them the same. COUNT(column) counts only non-null values, so it answers a different question. COUNT(DISTINCT column) counts different non-null values and is more expensive.

**Trap:** claiming COUNT(1) is faster.

**The weekly active users do not equal the sum of daily active users. Is the report broken?**

**Strong answer:** No. Distinct users are not additive, because one person can be active on several days. Weekly users must be counted from the detail, or from mergeable sketches. I would document that in the metric definition.

**How would you compute a conversion rate across regions?**

**Strong answer:** Sum conversions and visits over all regions and divide, with NULLIF to avoid division by zero. Averaging regional rates gives small regions too much weight. I would also show the regional rates, because an overall number can hide opposite trends.

**A GROUP BY runs out of memory. What can you do?**

**Strong answer:** I check the number of groups and skew, filter and select fewer columns first, pre-aggregate, and remove unnecessary DISTINCT. If the exact value is not required, I use an approximate distinct count. Then I consider more memory or a sort-based plan. If one key dominates, I treat it separately.

## Links

- Grain and Fact Tables
- Window Functions
