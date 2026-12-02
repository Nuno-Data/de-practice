# Conceptual, Logical and Physical Models

## Summary

Data models move from **business meaning** to **database implementation**. A conceptual model names the important things, a logical model defines attributes and relationships, and a physical model describes real tables. This section uses one retail store as its example.

## Key Concepts

| Level | Focus | Audience | Contains |
|---|---|---|---|
| Conceptual | What matters | Business and data teams | Entities and relationships |
| Logical | How data relates | Analysts and engineers | Attributes, keys, cardinality |
| Physical | How it is stored | Engineers | Tables, types, constraints, indexes |

- Logical models are usually independent of a specific database product
- Physical models respond to workload, platform and cost

## AWS and GCP

| Physical model | AWS | GCP |
|---|---|---|
| Transactional | RDS, Aurora | Cloud SQL, AlloyDB, Spanner |
| Document or key-value | DynamoDB, DocumentDB | Firestore, Bigtable |
| Analytical | Redshift | BigQuery |
| Main physical choices | Keys, indexes, Redshift sort and distribution | Keys, indexes, BigQuery partitions and clusters |

## Examples

**Conceptual:** customers place orders, and orders contain products.

**Logical:**

- Customer: customer_id, email, name
- Order: order_id, customer_id, ordered_at
- Product: product_id, name
- Order Item: order_id, product_id, quantity, unit_price

**Physical SQL:**

```sql
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL
);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers (customer_id),
    ordered_at TIMESTAMP NOT NULL
);
CREATE INDEX ix_orders_customer ON orders (customer_id, ordered_at);
```

**Test the model with a real question:**

```sql
INSERT INTO customers VALUES (1, 'ana@example.com', 'Ana'), (2, 'rui@example.com', 'Rui');
INSERT INTO orders VALUES (10, 1, '2026-01-01 10:00:00'), (11, 1, '2026-01-05 11:00:00');

SELECT c.name, COUNT(o.order_id) AS orders
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.name
ORDER BY c.name;
```

**Result:** Ana 2, Rui 0

## Common Pitfalls

- Creating tables before agreeing on business terms
- Putting product-specific details in a conceptual model
- Assuming a diagram is correct without testing real questions
- Letting the documented model drift from production

## Interview Questions

**1. What is the difference between logical and physical models?**

A logical model defines data and relationships. A physical model implements them on a chosen platform.

**2. Why make a conceptual model?**

To agree on scope and meaning before technical choices.

**3. Where do indexes belong?**

In the physical model, because they are an implementation choice.

## Links

- Entities, Relationships and Cardinality
- DDL and DML
