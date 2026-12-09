# Entities, Relationships and Cardinality

## Summary

An **entity** is something the business records, a **relationship** connects entities, and **cardinality** states how many instances can participate.

## Key Concepts

| Relationship | Example | Usual implementation |
|---|---|---|
| One-to-one | Customer and loyalty account | Unique foreign key |
| One-to-many | Customer and orders | Foreign key on the many side |
| Many-to-many | Orders and products | Junction table |

- **Optionality** says whether participation is required
- A junction table can have attributes, such as quantity
- A **weak entity** needs a parent for its identity, such as an order line

## Deep Dive

**An entity is something you must be able to recognize again**

The test for an entity is identity. If you need to say this is the same one as yesterday, it is an entity. A customer, an order and a machine qualify. A color usually does not: it is an attribute, unless the business tracks colors with their own suppliers and lifecycle. The same noun can be an attribute in one system and an entity in another, so the decision depends on what you must know about it, not on grammar.

**Cardinality has two halves**

Maximum cardinality asks: at most how many? Minimum cardinality asks: at least how many, zero or one? People remember the first and forget the second. One customer has many orders tells you where the foreign key goes. Whether an order may exist with no customer tells you if that key may be null, and therefore whether every report must use a left join. Always state both directions: an order belongs to exactly one customer, and a customer has zero or more orders.

**Reading a relationship as sentences**

Write two sentences and show them to the business. Each employee belongs to at least one and at most one department. Each department has zero or more employees. If someone objects, such as consultants work for two departments, you have just avoided a redesign. Sentences work better than crow's-foot notation for people outside data.

**Many-to-many: the relationship that became an entity**

A junction table is usually more than plumbing. Students enroll in courses, and enrollment has a date, a grade and a status. Once the relationship has attributes or a lifecycle, give it a proper name and treat it as an entity. A junction without a name, such as student_course, often hides a concept the business already has a word for.

Decide whether the pair may repeat. If a student can take the same course twice, the pair is not a key, and you need a term or attempt number. This is a frequent source of wrong primary keys.

**One-to-one: suspicious but sometimes right**

If two tables are truly one-to-one and always exist together, they may be one entity. Good reasons to separate them are security, such as salary data with restricted access, optional data that exists for few rows, very different update frequency, or ownership by different systems. Without such a reason, the split only adds joins.

**Recursive relationships and roles**

An employee reports to an employee. A product is a component of a product. The two ends play different roles, so name them: manager and report, parent and component. Ask whether cycles are possible and whether something can have more than one parent. A tree and a network need different queries, and a structure that is assumed to be a tree but is not will break recursive queries.

**Inheritance: kinds of things**

Payments can be by card, transfer or cash, each with its own attributes. There are three usual designs.

| Design | Advantage | Cost |
|---|---|---|
| One table with nullable columns | Simple queries | Many nulls, weak constraints |
| A shared table plus one per type | Clean and strict | More joins |
| One table per type | Simple per type | Hard to query together |

For analytics, one wide table with a type column is often practical. For strict transactional rules, shared plus subtype tables are clearer.

**Cardinality traps that create wrong numbers**

The **fan trap**: a parent joined to two independent children multiplies rows. One account with 3 contacts and 4 invoices becomes 12 rows. The **chasm trap**: a path that looks complete but is optional in the middle, so data disappears. If employees connect to projects only through teams, employees without a team vanish from an inner join. Both look like correct joins, and both are visible in the cardinalities if you look.

**Cardinality changes over time**

A customer has one address is true at one moment. Over history, a customer has many addresses, each with validity dates. Deciding whether the model describes now or history changes many one-to-one and one-to-many relationships into one-to-many and many-to-many. Ask this question early.

**Check assumed cardinality against data**

Documents describe intentions and data describes reality. Before relying on one-to-many, count. How many children per parent, at minimum, at maximum and on average? How many parents have none? How many children have an unknown parent? The answers also help you estimate join sizes.

**Profile a relationship**

```sql
CREATE TABLE customers AS SELECT * FROM (VALUES (1), (2), (3)) AS t(id);
CREATE TABLE orders AS SELECT * FROM (VALUES (10, 1), (11, 1), (12, 1), (13, 2), (14, 99)) AS t(id, customer_id);

SELECT MIN(n) AS fewest, MAX(n) AS most, ROUND(AVG(n), 2) AS average
FROM (SELECT c.id, COUNT(o.id) AS n FROM customers AS c LEFT JOIN orders AS o ON o.customer_id = c.id GROUP BY c.id) AS x;

SELECT COUNT(*) AS orphans FROM orders AS o WHERE NOT EXISTS (SELECT 1 FROM customers AS c WHERE c.id = o.customer_id);
```

**Result:** from 0 to 3 orders, 1.33 on average, and 1 orphan. The relationship is optional on the customer side and broken once on the order side.

## Examples

**SQL: many-to-many through order items**

```sql
CREATE TABLE orders (order_id INTEGER PRIMARY KEY);
CREATE TABLE products (product_id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE order_items (
    order_id INTEGER NOT NULL REFERENCES orders (order_id),
    product_id INTEGER NOT NULL REFERENCES products (product_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (order_id, product_id)
);
INSERT INTO orders VALUES (10), (11);
INSERT INTO products VALUES (1, 'Book'), (2, 'Pen');
INSERT INTO order_items VALUES (10, 1, 1), (10, 2, 3), (11, 2, 2);

SELECT p.name, COUNT(*) AS orders, SUM(i.quantity) AS units
FROM products AS p
JOIN order_items AS i ON i.product_id = p.product_id
GROUP BY p.product_id, p.name
ORDER BY p.name;
```

**Result:** Book 1 order and 1 unit. Pen 2 orders and 5 units.

**SQL: one-to-one**

```sql
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY);
CREATE TABLE loyalty_accounts (
    account_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL UNIQUE REFERENCES customers (customer_id)
);
```

**SQL: find relationships that break the expected cardinality**

```sql
CREATE TABLE staged_accounts (account_id INTEGER, customer_id INTEGER);
INSERT INTO staged_accounts VALUES (1, 7), (2, 7), (3, 8);

SELECT customer_id, COUNT(*) AS accounts
FROM staged_accounts
GROUP BY customer_id
HAVING COUNT(*) > 1;
```

**Result:** customer 7 has two accounts.

## Common Pitfalls

- Storing a comma-separated list instead of a junction table
- Confusing cardinality with current data volume
- Forgetting whether a relationship is optional
- Joining two one-to-many relationships and multiplying rows

## Interview Questions

**1. How do you model many-to-many?**

With a junction table containing foreign keys to both entities.

**2. How do you enforce one-to-one?**

Use a foreign key that is also unique.

**3. What is optionality?**

Whether an entity must participate in a relationship.

## Interview Answers in Depth

**Model a ride-sharing application.**

**Strong answer:** I first ask which questions the model must answer. Core entities are rider, driver, vehicle, trip and payment. A rider takes zero or more trips. A trip belongs to one rider, has zero or one assigned driver at first, and one vehicle when assigned. Driver to vehicle is many-to-many over time, so I model an assignment with validity dates. Trip has a status history, because requested, accepted, started and cancelled are events with times. Fare on the trip is the agreed amount at that time, separate from current prices. I allow several payments per trip for splits and refunds.

**Follow-up: what about a trip with several stops or shared riders?** Then stop becomes an entity with a sequence, and rider to trip becomes many-to-many.

**Trap:** drawing tables before asking about cancellations, splits and history.

**How do you implement a many-to-many relationship?**

**Strong answer:** With a junction table holding both foreign keys and any attributes of the relationship. I check whether the pair can repeat before using it as the key, index both directions according to the queries, and give it a business name if it has one.

**A join between orders, items and payments triples revenue. Explain it in modeling terms.**

**Strong answer:** It is a fan trap. Order is the parent of two independent one-to-many relationships, so the join produces every combination of item and payment. I aggregate each child to order grain first, or keep separate facts and drill across.

## Links

- Keys: Primary, Foreign, Natural, Surrogate
- Joins
