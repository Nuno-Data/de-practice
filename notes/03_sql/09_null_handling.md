# NULL Handling

## Summary

NULL means a value is **missing or unknown**. It is different from zero, false and an empty string in standard SQL. Comparisons with NULL usually produce **UNKNOWN**.

## Key Concepts

| Expression | Result |
|---|---|
| NULL = NULL | Unknown |
| NULL IS NULL | True |
| 5 + NULL | Null |
| COUNT(column) | Ignores nulls |
| COALESCE(a, b) | First non-null value |
| NULLIF(a, b) | Null when a equals b |

- WHERE keeps only rows whose condition is true
- Null sort order and uniqueness rules differ between databases
- IS DISTINCT FROM performs null-safe comparison in many databases

## Deep Dive

**NULL is a statement about knowledge**

Null does not mean empty or zero. It means that the value is not known or does not apply. Ask whether two unknown birthdays are equal, and the honest answer is that we do not know. That is exactly what SQL returns: not true, not false, but unknown. Once you accept three-valued logic, most surprises become predictable.

**The truth tables you need**

| Expression | Result |
|---|---|
| unknown AND false | false |
| unknown AND true | unknown |
| unknown OR true | true |
| unknown OR false | unknown |
| NOT unknown | unknown |

The last line is the important one. WHERE keeps only rows that are true. So both WHERE x = 5 and WHERE NOT (x = 5) exclude rows where x is null. The two conditions do not cover the whole table. A CHECK constraint behaves the other way: it rejects only false, so unknown passes. A CHECK of price > 0 accepts a null price unless the column is also NOT NULL.

**Three different reasons for a null**

- Not yet known: delivery date of an open order
- Not applicable: company number of a private person
- Lost: a failed join, a parsing error, a bug

They need different treatment, yet they look identical. In models that people query, make the meaning visible: an Unknown or Not applicable member, a status column, or a data-quality flag. A null that comes from a failed join is an error, and hiding it with COALESCE hides the error.

**Where nulls do damage**

- Arithmetic: price * (1 - discount) is null when discount is null, and the row silently leaves the sum
- Concatenation: in standard SQL, text combined with null becomes null
- NOT IN: one null removes all results
- Left joins: a WHERE on the right table removes unmatched rows
- Change detection: old <> new is unknown when one side is null, so the change is missed
- Unique constraints: many databases allow several nulls, and some do not by default
- Sorting: some databases put nulls first, others last

**COALESCE is a decision, not a cleanup**

Replacing null with zero changes the business meaning. An unknown score counted as zero lowers the average and may be used to reject someone. Before using COALESCE, write down why the replacement is correct. Put it as late as possible, so the original information stays available upstream.

**Comparing safely**

IS DISTINCT FROM compares values and treats null as an ordinary value: null is not distinct from null, and null is distinct from 5. It is the right tool for detecting changed rows. If your database lacks it, write the full condition with IS NULL. Avoid replacing null by a magic value in comparisons, because one day that value will be real.

**Nulls from outer joins look like data nulls**

After a left join, a null on the right may mean no match, or a match whose value is null. To tell them apart, test a column that can never be null, such as the right-side key.

**Two conditions that do not cover the table**

```sql
CREATE TABLE t AS SELECT * FROM (VALUES (1, 5), (2, 7), (3, NULL)) AS v(id, x);

SELECT (SELECT COUNT(*) FROM t WHERE x = 5) AS equal_five,
       (SELECT COUNT(*) FROM t WHERE NOT (x = 5)) AS not_five,
       (SELECT COUNT(*) FROM t) AS all_rows,
       (SELECT COUNT(*) FROM t WHERE x IS DISTINCT FROM 5) AS distinct_from_five;
```

**Result:** 1, 1, 3 and 2. Only IS DISTINCT FROM includes the null row.

## Examples

**Find and replace nulls**

```sql
CREATE TABLE customers (id INTEGER, city TEXT, discount REAL);
INSERT INTO customers VALUES (1, 'Porto', 10), (2, NULL, NULL), (3, 'Lisbon', 0);
SELECT id FROM customers WHERE city IS NULL;
SELECT id, COALESCE(city, 'Unknown') AS city FROM customers ORDER BY id;
```

**Result:** ID 2 is missing a city and displays Unknown.

**See three-valued logic**

```sql
SELECT COUNT(*) FROM customers WHERE city <> 'Porto';
SELECT COUNT(*) FROM customers WHERE city <> 'Porto' OR city IS NULL;
```

**Result:** 1, then 2

**Avoid division by zero**

```sql
CREATE TABLE campaigns (id INTEGER, clicks INTEGER, views INTEGER);
INSERT INTO campaigns VALUES (1, 5, 100), (2, 0, 0);
SELECT id, 1.0 * clicks / NULLIF(views, 0) AS rate FROM campaigns ORDER BY id;
```

**Result:** 0.05, then null

**Understand averages**

```sql
SELECT AVG(discount), AVG(COALESCE(discount, 0)) FROM customers;
```

**Result:** 5 and about 3.33. Choose based on what null means.

**Detect changed values, including nulls**

```sql
CREATE TABLE old_values (id INTEGER, value TEXT);
CREATE TABLE new_values (id INTEGER, value TEXT);
INSERT INTO old_values VALUES (1, NULL), (2, 'A'), (3, NULL);
INSERT INTO new_values VALUES (1, 'B'), (2, 'A'), (3, NULL);
SELECT o.id FROM old_values AS o JOIN new_values AS n ON n.id = o.id
WHERE o.value IS DISTINCT FROM n.value;
```

**Result:** 1

**Normalize blank text**

```sql
SELECT COALESCE(NULLIF(TRIM('   '), ''), 'Missing');
```

**Result:** Missing

## Common Pitfalls

- Writing column = NULL
- Replacing every null with zero
- Using NOT IN with nullable subquery results
- Expecting a nullable unique column to behave the same everywhere

## Interview Questions

**1. Why is NULL = NULL not true?**

Both values are unknown, so equality is unknown.

**2. How do you compare nullable values?**

Use IS DISTINCT FROM, or explicit IS NULL logic where needed.

**3. What does COALESCE do?**

It returns the first non-null argument.

## Interview Answers in Depth

**Why does NULL = NULL not return true?**

**Strong answer:** Null means unknown, so whether two unknowns are equal is also unknown. SQL uses three-valued logic, and WHERE keeps only true. I use IS NULL to test and IS DISTINCT FROM for null-safe comparison.

**A report is missing rows after someone added WHERE status <> 'cancelled'. Why?**

**Strong answer:** Rows with a null status give unknown and are removed. I ask what a null status means, then write the intention explicitly, such as status IS DISTINCT FROM 'cancelled', or handle null as its own category. I would also ask why status is nullable.

**Trap:** adding COALESCE without asking what null means.

**How do you treat nulls in a warehouse?**

**Strong answer:** I keep the source value in raw data, define the meaning in staging, and expose clear categories in marts. Dimension keys on facts are never null: I use unknown or not-applicable members. Measures may stay null when unknown, because zero would be a false statement. I test null rates and alert when they change.

## Links

- Filtering and Sorting
- Data Quality Dimensions
