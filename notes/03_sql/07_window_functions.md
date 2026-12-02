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

## Links

- Common Patterns: Deduplication, Gaps and Islands, Running Totals
- Window Functions in Spark
