# Window Functions

## Summary

Window functions calculate across related rows while **keeping each row**. They are essential for ranking, comparisons and running calculations.

## Key Concepts

| Function | Purpose |
|---|---|
| ROW_NUMBER | Unique sequence |
| RANK | Ties share rank, gaps follow |
| DENSE_RANK | Ties share rank, no gaps |
| LAG, LEAD | Previous or next row |
| FIRST_VALUE, LAST_VALUE | Values in the frame |
| SUM, AVG OVER | Windowed aggregates |

- PARTITION BY restarts the calculation
- ORDER BY defines sequence
- The **frame** limits included rows
- ROWS counts physical rows, while RANGE uses ordering values

## Deep Dive

**The idea: look around without losing the row**

GROUP BY answers a question about a group and gives you one row for it. A window function answers a question about a group, or a neighborhood, and writes the answer next to every row. That is why windows solve problems that GROUP BY cannot express directly: the latest row, the difference from yesterday, a running balance, a share of the total.

**Three parts, three questions**

- PARTITION BY: which rows belong together?
- ORDER BY: in what sequence should they be considered?
- Frame: which of those rows count for this one?

If you can answer these in words, the syntax follows. If you cannot, the requirement is not clear yet.

**The default frame, the most common hidden bug**

When you add ORDER BY to an aggregate window and write no frame, the standard default is RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW. RANGE includes all rows with the same ordering value as the current one. If two sales share a date, both receive the total that includes both. A running total that should go 10, 30, 60 shows 10, 60, 60. Write ROWS explicitly, and add a unique tie-breaker, when you want a row-by-row running total.

The same default explains why LAST_VALUE often appears broken: the frame ends at the current row, so the last value is the current one. Extend the frame to UNBOUNDED FOLLOWING, or use FIRST_VALUE with the opposite order.

**ROWS is not time**

ROWS BETWEEN 6 PRECEDING AND CURRENT ROW means seven rows. If a day is missing, it spans more than seven days, and your seven-day average is wrong without warning. Either join to a calendar so that every day has a row, or use a RANGE frame with an interval where supported. The first approach also makes the treatment of missing days explicit: zero sales and unknown sales are different things.

**Choosing a ranking function**

| Need | Function |
|---|---|
| Exactly one row per group | ROW_NUMBER with a full tie-breaker |
| Ties share a place, with gaps after | RANK |
| Ties share a place, no gaps | DENSE_RANK |
| Equal-sized buckets | NTILE |

Second highest distinct salary is DENSE_RANK = 2. The second row in salary order is ROW_NUMBER = 2. If two people share the top salary, the answers differ, so ask which one is meant.

ROW_NUMBER with ties and no tie-breaker can pick a different row on every run. In a deduplication step this makes the pipeline non-reproducible, which is very hard to debug.

**How it is executed and why it can be slow**

The engine typically brings each partition together, sorts it, and walks through it. Cost is mainly the sort, plus data movement in a distributed system. Several windows with the same partition and order can share one sort, so reuse the same definition. A window with no PARTITION BY may send all rows to one worker. Very large single partitions, such as a null customer or a test account, cause skew.

**When GROUP BY is better**

If you only need one row per group, GROUP BY is usually cheaper and clearer. Some databases also offer arg_max or similar functions, which return the value of one column for the row with the largest value of another, without a sort.

**The default frame in action**

```sql
CREATE TABLE sales AS SELECT * FROM (VALUES (1, DATE '2026-01-01', 10), (2, DATE '2026-01-02', 20), (3, DATE '2026-01-02', 30)) AS t(id, day, amount);

SELECT id,
    SUM(amount) OVER (ORDER BY day) AS default_frame,
    SUM(amount) OVER (ORDER BY day, id ROWS UNBOUNDED PRECEDING) AS explicit_rows
FROM sales ORDER BY id;
```

**Result:** default 10, 60, 60 and explicit 10, 30, 60

## AWS and GCP

**QUALIFY in Redshift and BigQuery:**

```text
SELECT city, day, amount
FROM sales
WHERE amount > 0
QUALIFY ROW_NUMBER() OVER (PARTITION BY city ORDER BY amount DESC, day) = 1;
```

## Examples

**Compare ranking functions**

```sql
CREATE TABLE scores (name TEXT, score INTEGER);
INSERT INTO scores VALUES ('Ana', 100), ('Rui', 100), ('Eva', 90);
SELECT name,
    ROW_NUMBER() OVER (ORDER BY score DESC, name) AS row_num,
    RANK() OVER (ORDER BY score DESC) AS rank_num,
    DENSE_RANK() OVER (ORDER BY score DESC) AS dense_num
FROM scores ORDER BY score DESC, name;
```

**Result:** Eva has 3, 3 and 2.

**Running total**

```sql
CREATE TABLE sales (day TEXT, city TEXT, amount REAL);
INSERT INTO sales VALUES
    ('2026-01-01', 'Porto', 10), ('2026-01-02', 'Porto', 20), ('2026-01-03', 'Porto', 60),
    ('2026-01-01', 'Lisbon', 5), ('2026-01-02', 'Lisbon', 15);
SELECT city, day, SUM(amount) OVER (
    PARTITION BY city ORDER BY day
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
) AS running_total
FROM sales ORDER BY city, day;
```

**Result:** Lisbon 5, 20. Porto 10, 30, 90.

**Change from the previous day**

```sql
SELECT city, day, amount - LAG(amount) OVER (PARTITION BY city ORDER BY day) AS change
FROM sales ORDER BY city, day;
```

**Result:** Lisbon null, 10. Porto null, 10, 40.

**Moving average of three rows**

```sql
SELECT day, AVG(amount) OVER (
    ORDER BY day ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
) AS moving_average
FROM sales WHERE city = 'Porto' ORDER BY day;
```

**Result:** 10, 15, 30

**Top row per group**

```sql
SELECT city, day, amount FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY city ORDER BY amount DESC, day) AS rn
    FROM sales
) AS x WHERE rn = 1 ORDER BY city;
```

**Result:** Lisbon 15, Porto 60

**Use LAST_VALUE with a full frame**

```sql
SELECT day, LAST_VALUE(amount) OVER (
    ORDER BY day ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
) AS final_amount
FROM sales WHERE city = 'Porto' ORDER BY day;
```

**Result:** 60 on every row

## Common Pitfalls

- Forgetting a tie-breaker in ROW_NUMBER
- Using the default frame with LAST_VALUE
- Treating ROWS as calendar days
- Filtering a window result in WHERE

## Interview Questions

**1. How are windows different from GROUP BY?**

Windows keep detail rows. GROUP BY returns one row per group.

**2. RANK or DENSE_RANK?**

RANK leaves gaps after ties. DENSE_RANK does not.

**3. How do you find the top N per group?**

Rank inside each partition, then filter in an outer query or with QUALIFY.

## Interview Answers in Depth

**Explain ROW_NUMBER, RANK and DENSE_RANK.**

**Strong answer:** For scores 100, 100, 90: ROW_NUMBER gives 1, 2, 3 and needs a tie-breaker to be deterministic. RANK gives 1, 1, 3. DENSE_RANK gives 1, 1, 2. I use ROW_NUMBER to keep one row, RANK for competition-style places, and DENSE_RANK for the Nth distinct value.

**Follow-up: find the second highest salary per department.** DENSE_RANK partitioned by department, ordered by salary descending, filtered to 2. I first ask whether ties count as one salary level.

**Write the latest record per customer.**

**Strong answer:** ROW_NUMBER partitioned by customer, ordered by updated_at descending and then by a unique or version column, keep 1. I mention the tie-breaker, because otherwise reruns can differ. If updates can arrive late, I order by the source version rather than the load time.

**Trap:** using MAX(updated_at) and joining back, which returns several rows on ties.

**What is the default window frame and why does it matter?**

**Strong answer:** With ORDER BY, the default is RANGE from the start to the current row, including peers with the same value. It makes running totals jump on ties and makes LAST_VALUE return the current value. I state the frame explicitly.

**How do you compute a seven-day moving average when days are missing?**

**Strong answer:** I build a calendar, left join the daily totals, decide whether missing means zero, then use ROWS between 6 preceding and current. Alternatively I use a RANGE interval frame if the platform supports it. I also decide what to do with the first six days.

## Links

- Common Patterns: Deduplication, Gaps and Islands, Running Totals
- Window Functions in Spark
