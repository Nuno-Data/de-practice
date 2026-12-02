# Normalization: 1NF to BCNF

## Summary

Normalization organizes data so that each fact is stored in the right place. It reduces duplication and prevents **insert, update and delete anomalies**.

## Key Concepts

| Form | Simple rule | Problem it addresses |
|---|---|---|
| 1NF | Atomic values, no repeating groups | Lists in columns |
| 2NF | 1NF, and non-key fields depend on the whole key | Partial dependency |
| 3NF | 2NF, and non-key fields do not depend on other non-key fields | Transitive dependency |
| BCNF | Every nontrivial determinant is a superkey | Remaining key-related dependencies |

- A **functional dependency** A -> B means one value of A determines one value of B
- 2NF matters when a candidate key has several columns

## AWS and GCP

| Model | AWS | GCP |
|---|---|---|
| Normalized OLTP | RDS, Aurora | Cloud SQL, AlloyDB, Spanner |
| Access-pattern design | DynamoDB | Firestore, Bigtable |
| Denormalized analytics | Redshift | BigQuery |

## Examples

**Before:** order_id, product_id, product_name, customer_id, customer_city, quantity

- product_id determines product_name
- customer_id determines customer_city
- order_id determines customer_id
- order_id and product_id determine quantity

**SQL: normalized tables**

```sql
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, city TEXT);
CREATE TABLE products (product_id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers (customer_id)
);
CREATE TABLE order_items (
    order_id INTEGER REFERENCES orders (order_id),
    product_id INTEGER REFERENCES products (product_id),
    quantity INTEGER,
    PRIMARY KEY (order_id, product_id)
);
```

**SQL: update a city in one place**

```sql
INSERT INTO customers VALUES (1, 'Porto');
INSERT INTO orders VALUES (10, 1), (11, 1);
UPDATE customers SET city = 'Lisbon' WHERE customer_id = 1;
SELECT o.order_id, c.city
FROM orders AS o JOIN customers AS c ON c.customer_id = o.customer_id
ORDER BY o.order_id;
```

**Result:** both orders show Lisbon. If orders need the delivery city at that time, store it as a separate order fact.

**SQL: detect a broken dependency**

```sql
CREATE TABLE wide_orders (order_id INTEGER, product_id INTEGER, product_name TEXT);
INSERT INTO wide_orders VALUES (10, 1, 'Book'), (11, 1, 'Books'), (12, 2, 'Pen');
SELECT product_id, COUNT(DISTINCT product_name) AS names
FROM wide_orders GROUP BY product_id
HAVING COUNT(DISTINCT product_name) > 1;
```

**Result:** product 1 has two names.

**BCNF example:** if each instructor teaches one course, and each student takes a course with one instructor, then instructor -> course can violate BCNF in (student, course, instructor). Split it into (instructor, course) and (student, instructor). The trade-off is that the student-and-course rule may need a separate constraint.

## Common Pitfalls

- Saying 3NF means "no duplicate values"
- Normalizing without knowing the functional dependencies
- Removing historical values that belong to a transaction
- Forcing analysts to use many joins without a good reason

## Interview Questions

**1. Explain 1NF, 2NF and 3NF.**

Use atomic values, remove partial dependencies, then remove transitive dependencies.

**2. Why normalize an OLTP database?**

To reduce inconsistent updates and protect integrity.

**3. What is BCNF?**

Every nontrivial determinant must be a superkey.

## Links

- Denormalization
- OLTP vs OLAP
