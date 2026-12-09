# Dimension Tables

## Summary

Dimensions give facts **context**: who, what, where, when and how. They provide the labels people use to filter, group and understand measures.

## Key Concepts

| Type | Purpose | Example |
|---|---|---|
| Conformed | Shared meaning | Product |
| Role-playing | Reused in several roles | Order and ship date |
| Junk | Groups small flags | Payment and gift flags |
| Degenerate | ID without its own table | Invoice number |
| Bridge | Resolves many-to-many | Customer segments |

- Use clear names and descriptive values
- Use special members such as **Unknown** and **Not applicable** for distinct missing cases
- Hierarchies can support drill-down, such as product to category

## Deep Dive

**Dimensions are where meaning lives**

A fact row says that key 4711 sold 3 units to key 88. Only the dimensions turn this into a sentence. The quality of a warehouse, as users experience it, is mainly the quality of its dimensions: clear names, complete values, useful groupings and trustworthy history. If analysts keep writing CASE expressions to clean or group values, the dimension is unfinished.

**Design for the person who filters**

Imagine someone building a report with drop-down lists. Every column of a dimension becomes a list. Codes such as 03 mean nothing. Mixed spellings produce three entries for one city. Nulls produce a blank line that nobody understands. Yes and No are better than 1 and 0. Premium customer and Standard customer are better than Y and N. These details look cosmetic, but they decide whether people trust the data.

**Hierarchies: fixed, uneven and changing**

A fixed hierarchy, such as day, month, quarter and year, belongs in columns of the same table, even though it repeats values. Uneven hierarchies, such as an organization with a different depth in each branch, do not fit in columns. Options are a fixed number of level columns filled downward, a bridge table with every ancestor and descendant pair, or a path. When the hierarchy itself changes, such as a sales reorganization, decide whether past results follow the old or new structure, exactly as with any changing attribute.

**The date dimension is not trivial**

It looks unnecessary, because databases know dates. But databases do not know your fiscal year, your holidays, your promotional weeks or your working days. Put them in one table and every report agrees. Include a row for unknown and one for not yet happened. Use time of day as a separate small dimension or a plain column, because a row for every second of every day would be enormous and useless.

**Roles**

An order has an order date, a ship date and a delivery date. They all use the same date dimension in different roles. Create views with renamed columns, such as ship_month, so that users do not see three columns called month and choose the wrong one.

**Junk dimensions**

Facts often carry several small flags: gift, express, paid online. Separate dimensions for each would clutter the model, and text flags in the fact are hard to describe. Combine them into one dimension with a row for each combination that occurs. Six flags with two values have at most 64 combinations. If the number of combinations approaches the number of facts, the flags are too varied and should not be combined.

**Mini-dimensions for fast-changing attributes**

Suppose customers have a credit score band, an age band and an activity band, and these change often. Type 2 on the main customer dimension would create a new row each time. Put the bands in a small separate dimension with one row per combination, and let the fact reference both the customer and the bands at that time. The big dimension stays stable, and history is kept by the fact.

**Unknown is not one thing**

| Member | Meaning |
|---|---|
| Unknown | It should exist, but we do not know it |
| Not applicable | It cannot exist here |
| Not yet | It may exist later |
| Invalid | A value arrived but is wrong |

Using separate members makes questions answerable: how many orders truly lack a customer because of an error? If everything is null, you cannot tell.

**Late-arriving members**

A fact arrives for customer 99 before the customer record. Create an inferred member with the business key and unknown attributes, and flag it. When the real record arrives, fill the attributes in. This keeps revenue complete and repairs itself. Loading to a general unknown member is simpler, but then the fact must be updated later, which is usually harder.

**Very large dimensions**

Dimensions are usually small, but customers of a global platform can be hundreds of millions. Then joins become expensive, Type 2 multiplies rows, and broadcast joins stop working. Use fewer tracked attributes, mini-dimensions, clustering on the join key, and copies of the few most used attributes in the fact.

**Privacy lives here**

Names, emails and birth dates sit in dimensions. That is helpful: you can restrict, mask or delete personal data in one table, while facts keep only surrogate keys. Design for erasure requests from the beginning, including the history rows and any wide tables that copied the attributes.

**Build an inferred member**

```sql
CREATE TABLE dim (customer_key INTEGER, customer_id VARCHAR, name VARCHAR, inferred BOOLEAN);
CREATE TABLE stg AS SELECT * FROM (VALUES (10, 'C1', 20), (11, 'C9', 30)) AS t(order_id, customer_id, amount);
INSERT INTO dim VALUES (1, 'C1', 'Ana', false);
INSERT INTO dim SELECT 2, customer_id, 'Unknown', true FROM stg WHERE customer_id NOT IN (SELECT customer_id FROM dim);

SELECT SUM(s.amount) AS total, COUNT(*) FILTER (WHERE d.inferred) AS inferred_rows
FROM stg AS s JOIN dim AS d USING (customer_id);

UPDATE dim SET name = 'Rui', inferred = false WHERE customer_id = 'C9';
SELECT name FROM dim ORDER BY customer_key;
```

**Result:** total 50 with 1 inferred row, so nothing was lost. Later Rui's details arrive and no fact needs to change.

## AWS and GCP

| Physical choice | AWS Redshift | GCP BigQuery |
|---|---|---|
| Small dimension | Consider ALL distribution | Broadcast join chosen by the engine |
| Large dimension | Distribution and sort keys | Clustering |
| Catalog | Glue Data Catalog | Knowledge Catalog |

## Examples

**SQL: handle an unknown member**

```sql
CREATE TABLE dim_customer (customer_key INTEGER PRIMARY KEY, customer_id TEXT, name TEXT);
INSERT INTO dim_customer VALUES (-1, NULL, 'Unknown'), (1, 'C7', 'Ana');
CREATE TABLE stg_sales (order_id INTEGER, customer_id TEXT, amount REAL);
INSERT INTO stg_sales VALUES (10, 'C7', 20), (11, 'C99', 30);

SELECT s.order_id, COALESCE(c.customer_key, -1) AS customer_key
FROM stg_sales AS s
LEFT JOIN dim_customer AS c ON c.customer_id = s.customer_id
ORDER BY s.order_id;
```

**Result:** order 10 maps to 1, and order 11 maps to -1.

**SQL: use date in two roles**

```sql
CREATE TABLE dim_date (date_key INTEGER PRIMARY KEY, full_date TEXT);
CREATE TABLE fact_orders (order_id INTEGER, order_date_key INTEGER, ship_date_key INTEGER);
INSERT INTO dim_date VALUES (20260101, '2026-01-01'), (20260103, '2026-01-03');
INSERT INTO fact_orders VALUES (10, 20260101, 20260103);

SELECT f.order_id, od.full_date AS ordered, sd.full_date AS shipped
FROM fact_orders AS f
JOIN dim_date AS od ON od.date_key = f.order_date_key
JOIN dim_date AS sd ON sd.date_key = f.ship_date_key;
```

**Result:** order 10 was ordered on January 1 and shipped on January 3.

**SQL: generate a date dimension (SQLite)**

```sql
WITH RECURSIVE dates(day) AS (
    SELECT DATE('2026-01-01')
    UNION ALL
    SELECT DATE(day, '+1 day') FROM dates WHERE day < '2026-01-03'
)
SELECT CAST(STRFTIME('%Y%m%d', day) AS INTEGER) AS date_key, day,
       CASE WHEN STRFTIME('%w', day) IN ('0', '6') THEN 1 ELSE 0 END AS is_weekend
FROM dates;
```

**Result:** three dates, with January 3 marked as a weekend.

## Common Pitfalls

- Using unexplained codes as labels
- Dropping facts whose dimension record arrives late
- Repeating slightly different versions of a shared dimension
- Using one null to mean both unknown and not applicable

## Interview Questions

**1. What is a role-playing dimension?**

One dimension used several times with different meanings.

**2. What is a junk dimension?**

A small dimension that groups related low-cardinality flags.

**3. How do you handle late-arriving dimensions?**

Use an inferred or unknown member, then apply a documented correction.

## Interview Answers in Depth

**What makes a good dimension table?**

**Strong answer:** A clear business meaning, a surrogate key plus a tested natural key, descriptive readable attributes, hierarchies where useful, explicit unknown members, and a documented change policy for each attribute. It should conform across facts. I judge it by whether users can filter and group without extra logic.

**What is a junk dimension and when would you use it?**

**Strong answer:** It groups unrelated low-cardinality flags into one small dimension, so the fact stays narrow and the flags get readable descriptions. I use it when the number of combinations is limited.

**Facts arrive before their dimension rows. How do you handle it?**

**Strong answer:** I do not drop them. I create an inferred member for the business key, load the fact, and complete the member later. I monitor inferred rows by age, because old ones indicate a broken feed. If the business key itself is missing, I use an explicit unknown member.

**Trap:** using an inner join in the fact load, which silently deletes revenue.

**How do you model an attribute that changes every day?**

**Strong answer:** Not with Type 2 on the main dimension. I put it on the fact, in a mini-dimension of bands, or in a periodic snapshot, depending on how it is analyzed.

## Links

- Slowly Changing Dimensions
- Star vs Snowflake Schema
