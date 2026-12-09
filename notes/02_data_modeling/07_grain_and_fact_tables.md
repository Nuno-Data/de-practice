# Grain and Fact Tables

## Summary

The **grain** says exactly what one fact row represents. Declare it before choosing columns, because unclear grain leads to duplicate rows and wrong totals.

## Key Concepts

| Fact type | One row represents | Example |
|---|---|---|
| Transaction | One event | One order line |
| Periodic snapshot | One entity and period | Daily stock by product |
| Accumulating snapshot | One process instance | One order's progress |
| Factless | An event or coverage | Student attendance |

**Measure types**

| Measure type | Can sum across | Example |
|---|---|---|
| Additive | All dimensions | Sales amount |
| Semi-additive | Some dimensions | Account balance |
| Non-additive | None directly | Ratio |

- A **degenerate dimension** is an identifier kept on the fact, such as order number

## Deep Dive

**Grain is a sentence, and you must be able to say it**

One row per order line. One row per account per day. One row per patient admission, updated until discharge. If you cannot finish the sentence one row represents, you are not ready to choose columns. Most arguments about numbers are really arguments about grain that nobody wrote down.

**Grain is stated in business terms and verified with keys**

The sentence says what a row means. The key proves it. If the grain is one row per order line, then order_id and line_number must be unique. Write the sentence in the model's description and turn it into a uniqueness test. When the test fails one day, either the data is wrong or the business changed. Both are important to know.

**Mixing grains is the original sin**

Put the order's shipping fee of 10 on each of its 3 lines and any sum gives 30. There are three honest solutions. Create a separate fact at order grain. Allocate the fee to lines by a documented rule, such as by value, making sure rounding still adds up exactly. Or leave it out of this fact. Repeating it and telling users not to sum it is not a solution, because somebody will.

**Allocation and the missing cent**

Splitting 10.00 across three equal lines gives 3.33 three times, which is 9.99. Reconciliation fails by a cent on thousands of orders, and people lose trust. Give the remainder to one line by a deterministic rule, such as the largest line and then the lowest line number. Test that the allocated total equals the original for every order.

**The three classic fact types answer different questions**

A **transaction** fact records events and grows forever. It answers what happened. A **periodic snapshot** records state at regular intervals, whether or not anything happened. It answers how much there was at each moment, such as daily stock. You could derive stock from all movements since the beginning, but that is slow and fails if any movement was missed. An **accumulating snapshot** has one row per process instance, with a date for each milestone, and is updated as it advances. It answers how long each step takes.

| Type | Rows | Updated | Typical question |
|---|---|---|---|
| Transaction | One per event | Rarely | How much did we sell? |
| Periodic snapshot | One per entity and period | No, or only the current period | What was the balance? |
| Accumulating snapshot | One per process | Yes | How long does delivery take? |

Many businesses need more than one for the same process, and that is not duplication: they have different grains and purposes.

**Additivity decides what BI users can safely do**

Additive measures can be summed over every dimension. Semi-additive measures, such as balances and stock, can be summed across accounts but not across time: the sum of 30 daily balances means nothing. Use the last value, the average or the maximum, and say which one. Non-additive measures, such as ratios, must be recomputed from their parts. Store numerator and denominator, not only the ratio.

**Factless facts are not empty**

A student attending a class is an event with no amount. The row itself is the information, and you count rows. Another kind records coverage: which products were on promotion in which store. Combined with sales, it answers a question sales alone cannot: which promoted products did not sell? Events that did not happen leave no rows, so you need the coverage table to find them.

**Nulls in facts**

A null measure is acceptable when the value is unknown, because aggregates skip it. A null foreign key is not, because rows disappear in joins. Point to an unknown or not-applicable member instead.

**Late and changing facts**

Corrections can be handled in two ways. Update the row, which is simple but loses what was reported before. Or add an adjusting row with a negative amount, which keeps an audit trail and works well in finance. Decide before building, because reports and reconciliation depend on it.

**Size estimation, an interview favorite**

Suppose 2 million orders per day with 3 lines each. That is 6 million rows per day and about 2.2 billion per year. With 15 columns averaging 8 bytes, a row is about 120 bytes, so 260 GB per year uncompressed, and perhaps 50 to 90 GB with typical columnar compression. State your assumptions and round. The interviewer wants the reasoning, not the decimals.

**Allocate without losing a cent**

```sql
CREATE TABLE lines AS SELECT * FROM (VALUES (1, 1), (1, 2), (1, 3)) AS t(order_id, line);
CREATE TABLE fees AS SELECT 1 AS order_id, 1000 AS fee_cents;

WITH a AS (
    SELECT l.order_id, l.line, f.fee_cents, f.fee_cents // COUNT(*) OVER (PARTITION BY l.order_id) AS base,
           f.fee_cents % COUNT(*) OVER (PARTITION BY l.order_id) AS remainder,
           ROW_NUMBER() OVER (PARTITION BY l.order_id ORDER BY l.line) AS rn
    FROM lines AS l JOIN fees AS f USING (order_id)
)
SELECT line, base + CASE WHEN rn <= remainder THEN 1 ELSE 0 END AS cents FROM a ORDER BY line;
```

**Result:** 334, 333 and 333 cents, which add up to exactly 1000.

## AWS and GCP

| Physical choice | AWS Redshift | GCP BigQuery |
|---|---|---|
| Large fact layout | Sort key and distribution style | Partitioning and clustering |
| Uniqueness | Test declared keys | Test declared keys |
| Streaming facts | Streaming ingestion | Storage Write API |

## Examples

**SQL: transaction facts and an additive measure**

```sql
CREATE TABLE fact_order_lines (
    order_id INTEGER, line_number INTEGER, quantity INTEGER, amount REAL,
    PRIMARY KEY (order_id, line_number)
);
INSERT INTO fact_order_lines VALUES (10, 1, 2, 40), (10, 2, 1, 10), (11, 1, 1, 20);
SELECT COUNT(DISTINCT order_id) AS orders, COUNT(*) AS lines, SUM(amount) AS sales
FROM fact_order_lines;
```

**Result:** 2 orders, 3 lines, 70 sales

**SQL: handle a semi-additive measure**

```sql
CREATE TABLE fact_stock (stock_date TEXT, product_id INTEGER, units INTEGER);
INSERT INTO fact_stock VALUES
    ('2026-01-30', 1, 8), ('2026-01-31', 1, 6),
    ('2026-01-30', 2, 4), ('2026-01-31', 2, 5);
SELECT SUM(units) AS month_end_units
FROM fact_stock
WHERE stock_date = (SELECT MAX(stock_date) FROM fact_stock);
```

**Result:** 11. Adding all four daily values would be wrong.

**SQL: calculate a ratio from additive parts**

```sql
CREATE TABLE fact_margin (sales REAL, profit REAL);
INSERT INTO fact_margin VALUES (100, 50), (900, 90);
SELECT ROUND(AVG(profit / sales), 3) AS wrong_average,
       ROUND(SUM(profit) / SUM(sales), 3) AS total_margin
FROM fact_margin;
```

**Result:** 0.3 is a simple average, while the overall margin is 0.14.

**SQL: test declared grain**

```sql
SELECT order_id, line_number, COUNT(*)
FROM fact_order_lines
GROUP BY order_id, line_number
HAVING COUNT(*) > 1;
```

**Result:** no rows means the declared grain is unique.

## Common Pitfalls

- Mixing order-level and line-level measures
- Saying grain is "sales data"
- Summing balances across time
- Averaging ratios without weights

## Interview Questions

**1. What is grain?**

The exact meaning of one fact row.

**2. Give a semi-additive measure.**

Inventory can be summed across products but not across days.

**3. How do you store an order shipping fee in a line-level fact?**

Use a separate order-level fact or allocate it with a documented rule.

## Interview Answers in Depth

**What is grain, and why do you declare it first?**

**Strong answer:** Grain is what one fact row represents. I declare it first because it decides which dimensions and measures are valid: each must have a single value at that grain. It also gives me the uniqueness test. Mixed grain is the main cause of double counting.

**Trap:** answering "the level of detail" and stopping. Give a concrete sentence and the key that proves it.

**How do you model daily account balances?**

**Strong answer:** A periodic snapshot: one row per account per day, with balance as a semi-additive measure. Across accounts I sum, across time I use the closing or average balance. I include days without movement, so that every day is present. If transactions exist too, I reconcile opening balance plus movements with closing balance.

**How would you measure how long orders take at each step?**

**Strong answer:** An accumulating snapshot with one row per order and dates for placed, paid, shipped and delivered, plus durations. Unreached milestones point to a not-yet member. I update the row as events arrive, and I also keep the events, because orders can go backwards or repeat a step.

**Follow-up: what if steps are optional or repeated?** Then an event fact is the base, and I derive the snapshot with clear rules, such as the first or last occurrence.

**Can a fact table have no measures?**

**Strong answer:** Yes. A factless fact records events such as attendance, or coverage such as products on promotion. Coverage lets us ask about things that did not happen.

## Links

- Dimension Tables
- Aggregations and GROUP BY
