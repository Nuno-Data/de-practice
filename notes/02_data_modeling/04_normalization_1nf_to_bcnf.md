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

## Deep Dive

**The purpose in one sentence**

Normalization puts each fact in exactly one place, so that it can be changed once and can never disagree with itself. Everything else, the forms and the dependencies, is the method for reaching that goal.

**The three anomalies, as daily pain**

Imagine one table with order, customer, customer city, product and product price. If a customer moves, you must update every row with that customer, and if one is missed the customer lives in two cities. That is the update anomaly. You cannot add a new product until someone orders it, because the key needs an order. That is the insert anomaly. If you delete the only order of a product, you lose its price. That is the delete anomaly. If you can tell this story, you understand normalization better than someone who recites definitions.

**Functional dependency: the only tool you need**

A determines B means that if two rows have the same A they must have the same B. It is a statement about the business, not about today's data. In your sample every city may have one postal code, but that does not make it a rule. You discover dependencies by asking people, and you use data only to disprove them.

**The forms as questions**

- 1NF: does each field hold one value of one kind, with no repeating groups?
- 2NF: does any non-key field depend on only a part of a composite key?
- 3NF: does any non-key field depend on another non-key field?
- BCNF: is there any determinant that is not a candidate key?

A well-known summary says that every non-key attribute must depend on the key, the whole key, and nothing but the key. The first part is 1NF in spirit, the whole key is 2NF, and nothing but the key is 3NF.

**Work through it**

Start with: order_id, product_id, order_date, customer_id, customer_city, product_name, quantity. The key is order_id and product_id. Quantity depends on both, so it stays. Order_date and customer_id depend only on order_id, which violates 2NF, so move them to orders. Product_name depends only on product_id, so move it to products. Now orders has order_id, order_date, customer_id and customer_city. The city depends on the customer, which is not the key, so it violates 3NF. Move it to customers. The result is four tables, each about one thing.

**Is JSON or an array a violation of 1NF?**

In the classical sense an array in a column breaks 1NF, because you cannot constrain or reference its elements normally. Modern databases can query nested data efficiently, so the practical question is different: do you need to filter, join, constrain or update the elements individually? If yes, model them as rows. If the value is always read and written as a whole, storing it nested can be reasonable.

**BCNF, the form people stumble on**

BCNF matters when there are overlapping candidate keys. Suppose each teacher teaches one subject, and a student has one teacher per subject. The table (student, subject, teacher) has key (student, subject). It is in 3NF, but teacher determines subject and teacher is not a key, so the teacher's subject is repeated in many rows and could become inconsistent. BCNF splits it into (teacher, subject) and (student, teacher). The price is that the rule one teacher per subject for each student can no longer be enforced by a simple key. This shows that higher normal forms are not always better: sometimes you trade one enforceable rule for another.

**Beyond BCNF, briefly**

Fourth normal form separates independent many-valued facts. If a person has several skills and several languages, and the two are unrelated, storing every combination creates false links. Use two tables. In practice, most designers stop at 3NF or BCNF but naturally avoid this mistake.

**Historical values are not redundancy**

The price on an order line equals the product price only at that moment. Removing it because it already exists in products destroys history. Ask whether the two values must always be equal. If they are allowed to differ, they are different facts.

**When to stop**

In transactional systems, 3NF is a sensible default. In analytics, controlled redundancy makes sense, because one pipeline writes and many people read. Knowing the normalized form first lets you denormalize deliberately and know which copies must be kept equal.

**Detect a dependency that does not hold**

```sql
CREATE TABLE flat AS SELECT * FROM (VALUES (1, 'A', 'Porto'), (2, 'A', 'Porto'), (3, 'A', 'Lisbon'), (4, 'B', 'Faro')) AS t(order_id, customer, city);

SELECT customer, COUNT(DISTINCT city) AS cities FROM flat GROUP BY customer HAVING COUNT(DISTINCT city) > 1;
```

**Result:** customer A has 2 cities. Either the data is inconsistent, or the city belongs to the order and not to the customer. Only the business can say which.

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

## Interview Answers in Depth

**Explain the normal forms with an example.**

**Strong answer:** I take one wide order table. 1NF removes lists such as several products in a field. 2NF moves attributes that depend on part of the key: product name goes to products, order date to orders. 3NF moves attributes that depend on other non-key attributes: customer city goes to customers. BCNF requires every determinant to be a key. The reason is to avoid update, insert and delete anomalies.

**Follow-up: what is a functional dependency?** A business rule that one set of values determines another. Data can disprove it but not prove it.

**Trap:** defining 3NF as no duplicate data. Repeated values are fine if they are different facts.

**Is a fully normalized model always best?**

**Strong answer:** No. It protects integrity and suits many small writes. For analytical reads it may need many joins, so I denormalize in a controlled layer with one authoritative source. Even in OLTP I may keep a derived value for performance, if I can guarantee how it stays correct.

**You inherit a 200-column table. How do you approach it?**

**Strong answer:** I identify what one row represents and find the key. I group columns by what determines them, testing dependencies on data and confirming with owners. I look for repeated groups, such as phone1 to phone5, and for unrelated lifecycles. I design the target, then migrate gradually with views that preserve the old interface.

## Links

- Denormalization
- OLTP vs OLAP
