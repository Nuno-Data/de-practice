# Inmon vs Kimball

## Summary

Inmon and Kimball are two approaches to a data warehouse. **Inmon** centers on an integrated, normalized enterprise warehouse. **Kimball** builds dimensional models connected by conformed dimensions.

## Key Concepts

| Aspect | Inmon | Kimball |
|---|---|---|
| Starting point | Enterprise data | Business process |
| Core model | Integrated, usually 3NF | Dimensional |
| Delivery | Data marts from the central warehouse | Process marts with shared dimensions |
| Strength | Enterprise integration | Fast, usable analytics |
| Trade-off | More design before delivery | Needs discipline around conformance |

- Many teams combine an integrated layer with dimensional marts
- Kimball does not mean isolated departmental marts

## AWS and GCP

| Layer | AWS | GCP |
|---|---|---|
| Raw | S3 | Cloud Storage |
| Integrated warehouse | Redshift | BigQuery |
| Dimensional marts | Redshift schemas | BigQuery datasets |
| Governance | Lake Formation, Glue Data Catalog | Knowledge Catalog, BigQuery policies |

## Examples

**SQL: an integrated layer feeding a mart**

```sql
CREATE TABLE int_customer (customer_id INTEGER PRIMARY KEY, name TEXT, city TEXT);
CREATE TABLE int_order (order_id INTEGER PRIMARY KEY, customer_id INTEGER, amount REAL);
INSERT INTO int_customer VALUES (1, 'Ana', 'Porto'), (2, 'Rui', 'Lisbon');
INSERT INTO int_order VALUES (10, 1, 40), (11, 2, 20);

CREATE VIEW dim_customer AS
SELECT customer_id AS customer_key, name, city FROM int_customer;
CREATE VIEW fact_sales AS
SELECT order_id, customer_id AS customer_key, amount FROM int_order;

SELECT c.city, SUM(f.amount) AS sales
FROM fact_sales AS f JOIN dim_customer AS c ON c.customer_key = f.customer_key
GROUP BY c.city ORDER BY c.city;
```

**Result:** Lisbon 20, Porto 40

**SQL: check that marts use conformed categories**

```sql
CREATE TABLE sales_categories (category TEXT);
CREATE TABLE stock_categories (category TEXT);
INSERT INTO sales_categories VALUES ('Books'), ('Office');
INSERT INTO stock_categories VALUES ('Book'), ('Office');
SELECT category FROM sales_categories
EXCEPT
SELECT category FROM stock_categories;
```

**Result:** Books does not match the stock mart.

**How to choose:**

1. Clarify urgent business needs
1. Assess source complexity
1. Agree on shared entities
1. Deliver a useful first increment

## Common Pitfalls

- Treating the choice as all or nothing
- Building marts with no shared definitions
- Spending years on a central model before delivering value
- Copying a historical architecture without considering current tools

## Interview Questions

**1. What is the main difference?**

Inmon starts from an integrated enterprise model. Kimball starts from dimensional business processes.

**2. Can you combine them?**

Yes. An integrated layer can feed dimensional marts.

**3. Which is faster to deliver?**

Kimball often delivers a first process sooner, but scope and team matter.

## Links

- Dimensional Modeling (Kimball)
- Data Marts
