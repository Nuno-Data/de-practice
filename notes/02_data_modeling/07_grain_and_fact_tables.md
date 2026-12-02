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

## Links

- Dimension Tables
- Aggregations and GROUP BY
