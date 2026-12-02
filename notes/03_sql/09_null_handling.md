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

## Links

- Filtering and Sorting
- Data Quality Dimensions
