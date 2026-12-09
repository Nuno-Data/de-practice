# Star vs Snowflake Schema

## Summary

A **star schema** joins facts directly to denormalized dimensions. A **snowflake schema** splits dimension attributes into more related tables.

## Key Concepts

| Aspect | Star | Snowflake |
|---|---|---|
| Dimensions | Denormalized | Normalized |
| Joins | Fewer | More |
| Usability | Simpler | More complex |
| Redundancy | More | Less |
| Shared hierarchy updates | More rows | Usually fewer rows |

- A **galaxy schema** has several facts that share dimensions
- Snowflake schema and the Snowflake platform are different things

## Deep Dive

**Same information, different shape**

A star keeps product, category and department in one product table. A snowflake puts them in three linked tables. Nothing is lost or gained in information. The choice is about who pays: the star pays in repeated text, the snowflake pays in joins and in the mental effort of everyone who writes a query.

**The storage argument is weaker than it looks**

Snowflaking saves the repetition of category names in the product dimension. Take 100,000 products with a 20-byte category name: 2 MB. A fact table with 5 billion rows is hundreds of GB. Columnar compression then replaces repeated text with small codes anyway. Saving 2 MB to make every query longer is rarely wise. Dimensions are small compared with facts, so optimizing their storage optimizes the wrong thing.

**The join argument is subtler than it looks**

Extra joins to tiny tables are cheap in modern engines: they are broadcast or hashed in memory. But optimizers must choose among more plans, estimates pass through more steps, and filters on the outer tables must be pushed back to the fact. A filter on department in a star is one step from the fact. In a snowflake it is three, and the engine may only discover after scanning the fact that most rows were not needed. Features that prune fact partitions from dimension filters work best when the filter is one join away.

**The human argument decides**

In a star, an analyst finds everything about products in one place. In a snowflake, they must know that brand is linked from product but country is linked from brand owner. BI tools can hide this, but people also write SQL. The more tables, the more ways to join wrongly. A useful compromise is to store a snowflake for maintenance and publish a star as a view or table.

**When a snowflake is a good decision**

- The hierarchy is large, shared and maintained by another team
- Outer attributes change often, and updating millions of dimension rows is costly
- A group of attributes applies only to a subset and is numerous
- The same hierarchy must be used at several grains, such as facts at product and at category level
- Security requires separating some attributes

Notice that none of these is saving disk space.

**Facts at different grains of one hierarchy**

Sales are by product and the budget is by category. If category exists only as text inside product, the budget fact has no table to join to. A conformed category dimension solves this. You can keep the category attributes in the product dimension for convenience as well, as long as both come from the same source and are tested to agree.

**Outriggers**

Sometimes a dimension points to another one, for example a customer with a first-purchase date that links to the date dimension. One link like this is called an outrigger and is acceptable when used sparingly. If you find chains of them, you have quietly built a snowflake.

**Galaxy: the normal state of a warehouse**

Real warehouses have many facts sharing dimensions: a constellation. Star and snowflake describe the neighborhood of one fact. The important design rule at this level is conformance, not shape.

**A quantitative check you can do**

Before deciding, measure. Create both shapes with realistic data, run the ten most frequent queries, compare time, bytes read and plan, and count how many joins a typical user writes. If the difference is small, choose the simpler one for people.

**Do not confuse the name**

The snowflake schema is a modeling style. Snowflake is a data platform. You can use a star schema in Snowflake, and it is the common choice there. Interviewers sometimes mix the terms on purpose to see whether you clarify.

**Two grains need a shared category**

```sql
CREATE TABLE dim_product AS SELECT * FROM (VALUES (1, 'Novel', 'Books'), (2, 'Atlas', 'Books'), (3, 'Pen', 'Office')) AS t(product_key, name, category);
CREATE TABLE fact_sales AS SELECT * FROM (VALUES (1, 60), (2, 30), (3, 10)) AS t(product_key, amount);
CREATE TABLE fact_budget AS SELECT * FROM (VALUES ('Books', 100), ('Office', 5), ('Toys', 20)) AS t(category, budget);

WITH s AS (SELECT p.category, SUM(f.amount) AS sales FROM fact_sales AS f JOIN dim_product AS p USING (product_key) GROUP BY p.category)
SELECT category, COALESCE(s.sales, 0) AS sales, COALESCE(b.budget, 0) AS budget
FROM s FULL JOIN fact_budget AS b USING (category) ORDER BY category;
```

**Result:** Books 90 of 100, Office 10 of 5, Toys 0 of 20. The full join keeps categories that exist on only one side.

## AWS and GCP

| Choice | AWS Redshift | GCP BigQuery |
|---|---|---|
| Star | Small dimensions may use ALL distribution | Keep joins simple and cluster large tables |
| Snowflake | Check data movement across joins | Check bytes processed and shuffle |
| Nested alternative | SUPER | STRUCT and ARRAY |

## Examples

**SQL: star query**

```sql
CREATE TABLE star_product (product_key INTEGER PRIMARY KEY, name TEXT, category TEXT);
CREATE TABLE fact_sales (product_key INTEGER, amount REAL);
INSERT INTO star_product VALUES (1, 'Book', 'Reading'), (2, 'Pen', 'Office');
INSERT INTO fact_sales VALUES (1, 40), (1, 20), (2, 10);

SELECT p.category, SUM(f.amount) AS sales
FROM fact_sales AS f
JOIN star_product AS p ON p.product_key = f.product_key
GROUP BY p.category ORDER BY p.category;
```

**SQL: equivalent snowflake query**

```sql
CREATE TABLE category (category_key INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE snow_product (product_key INTEGER PRIMARY KEY, name TEXT, category_key INTEGER);
INSERT INTO category VALUES (1, 'Reading'), (2, 'Office');
INSERT INTO snow_product VALUES (1, 'Book', 1), (2, 'Pen', 2);

SELECT c.name AS category, SUM(f.amount) AS sales
FROM fact_sales AS f
JOIN snow_product AS p ON p.product_key = f.product_key
JOIN category AS c ON c.category_key = p.category_key
GROUP BY c.name ORDER BY c.name;
```

**Result for both:** Office 10, Reading 60

**SQL: expose a snowflake as a star**

```sql
CREATE VIEW product_for_users AS
SELECT p.product_key, p.name, c.name AS category
FROM snow_product AS p
JOIN category AS c ON c.category_key = p.category_key;
SELECT * FROM product_for_users ORDER BY product_key;
```

**Result:** users get one simple product table.

## Common Pitfalls

- Snowflaking only to save a small amount of storage
- Assuming a star is always faster without measuring
- Joining facts directly at different grains
- Confusing schema type with a vendor

## Interview Questions

**1. Which would you choose for BI?**

Usually a star, because it is easier to understand and query.

**2. When is snowflaking useful?**

When a large, shared or separately governed hierarchy justifies the extra join.

**3. What is a galaxy schema?**

Several fact tables connected through shared dimensions.

## Interview Answers in Depth

**Star or snowflake schema: which do you choose?**

**Strong answer:** A star by default for analytics, because it is easier to understand and has fewer join paths. The storage saved by snowflaking small dimensions is usually irrelevant. I snowflake when a hierarchy is shared across grains, changes independently, is very large or has separate ownership, and even then I often expose a star to users.

**Follow-up: is a snowflake slower?** Not necessarily. Small joins are cheap. But more joins can mean worse estimates and less pruning, so I would measure.

**Trap:** justifying the snowflake mainly by disk savings.

**What is a galaxy schema?**

**Strong answer:** Several facts that share conformed dimensions. It is what most warehouses are. The key is that shared dimensions mean the same everywhere, so results can be compared.

**Our BI tool is slow on a snowflake with nine joins. What would you do?**

**Strong answer:** I look at the plan and confirm where the time goes. If joins and estimates dominate, I flatten the small hierarchies into one dimension, keep the normalized source for maintenance, and test that both agree. If the fact scan dominates, I work on partitioning, clustering or an aggregate, because flattening would not help.

## Links

- Dimensional Modeling (Kimball)
- Snowflake Essentials
