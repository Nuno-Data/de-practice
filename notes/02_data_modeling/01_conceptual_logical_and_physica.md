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

## Deep Dive

**Why three models instead of one**

A database table answers many questions at once: what the business means, how facts relate, and how bytes are stored. When people argue about all three together, the discussion goes in circles. Somebody says a customer can have several addresses, somebody else says that will make the query slow, and a third person asks about the data type. The three levels separate these conversations. First agree on meaning, then on structure, then on implementation. A change at one level should not force you to reopen the others without a reason.

**Conceptual: agreeing on words**

This level looks trivial and is where the most expensive mistakes are made. Ask three departments what a customer is. Sales may mean a company that could buy. Finance means someone who has been invoiced. Support means a person who opened a ticket. If you build one customer table without noticing, every count will be disputed for years. The output of this step is small: a few entities, their relationships, and a definition for each written in business language. A good definition says what is included, what is excluded, what identifies one instance, and when it begins and ends to exist.

Useful questions at this stage are concrete. Can an order exist without a customer? Can one order be paid by two people? What happens when two companies merge? When is a subscription considered cancelled, at the request or at the end of the period? Edge cases reveal the real rules.

**Logical: structure without technology**

Here you add attributes, keys and cardinalities, and you normalize or shape the model dimensionally according to its purpose. It should still make sense on any relational platform. You decide that an order item is identified by order and line number, that email belongs to the customer and not to the order, and that the price on the order item is a copy made at the time of sale, because the product price will change later. That last decision is important: it looks like redundancy, but it is a different fact. The product has a current price. The order item has the price that was agreed.

**Physical: designing for the machine and the workload**

Now you choose types, indexes, partitions, distribution, compression and constraints. The same logical model can become very different physical ones. In PostgreSQL an order table may have a B-tree on customer and date. In BigQuery it may be partitioned by date, clustered by customer, and contain its items as a repeated nested field. In DynamoDB it may disappear into a single table designed around access patterns. The logical model is the reference that tells you whether these designs still represent the same truth.

Type choices deserve attention. Money needs an exact decimal and a currency. Identifiers with leading zeros are text. Timestamps need a clear time-zone meaning. A column that is too small fails in production, and a text column that accepts anything moves validation to every reader.

**A complete small example**

Conceptual: a member borrows copies of a book. Logical: the crucial discovery is that a book and a copy are different things. A title has an ISBN and an author. A copy has a barcode and a condition, and it is the copy that is borrowed. If you miss this, you cannot represent two members borrowing the same title. Physical: the loan table gets an index on copy with a filter for loans not yet returned, and a uniqueness rule so that a copy has at most one open loan. Each level contributed something the others could not.

**How models fail in practice**

- The diagram is made once and never updated, so nobody trusts it
- Source tables are copied and called a model
- Physical concerns, such as avoiding a join, distort the meaning early
- Definitions live in people's heads and leave with them
- The model supports today's report and nothing else

The remedy for drift is to keep the model close to the code: descriptions, keys and tests in the same repository as the transformations, reviewed in the same change.

**How much modeling is enough?**

For a prototype, a page with entities, keys and definitions is enough. For a platform used by many teams, the cost of ambiguity is far larger than the cost of design. A useful rule is to invest in modeling in proportion to the number of people who will depend on it and the difficulty of changing it later.

**Enforce a logical rule physically**

```sql
CREATE TABLE copies (barcode VARCHAR PRIMARY KEY, isbn VARCHAR NOT NULL);
CREATE TABLE loans (loan_id INTEGER PRIMARY KEY, barcode VARCHAR, member_id INTEGER, returned BOOLEAN);
INSERT INTO copies VALUES ('c1', 'isbn1'), ('c2', 'isbn1');
INSERT INTO loans VALUES (1, 'c1', 7, false), (2, 'c2', 8, false), (3, 'c1', 9, false);

SELECT barcode, COUNT(*) AS open_loans FROM loans WHERE NOT returned GROUP BY barcode HAVING COUNT(*) > 1;
```

**Result:** c1 has 2 open loans, which breaks the rule. Two members may share a title, but not a copy.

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

## Interview Answers in Depth

**What is the difference between conceptual, logical and physical models?**

**Strong answer:** The conceptual model captures business entities, relationships and definitions, so people agree on meaning. The logical model adds attributes, keys, cardinality and normalization, independent of a product. The physical model implements it on a platform with types, indexes, partitions and constraints based on the workload. I keep them distinct because each answers a different question and changes for different reasons.

**Follow-up: do you really make three diagrams?** Not always. For small work I write definitions and keys, then the tables. I do always make the decisions at each level, even if they fit on one page.

**Trap:** describing them as three levels of detail of the same picture. They differ in purpose, not only in detail.

**How would you start modeling a domain you do not know?**

**Strong answer:** I start from the decisions people make and the questions they ask. I collect real documents, such as invoices and screens, and interview users with concrete cases and exceptions. I write definitions, find entities and relationships, and declare what identifies each one. Then I test the model by answering real questions and inserting awkward examples. Only then do I choose the physical design.

**Two teams define "active customer" differently. What do you do?**

**Strong answer:** I do not choose silently. I write both definitions, show the difference in numbers, and find which decision each supports. Often both are valid and need different names, such as purchasing customer and logged-in customer. If one must win, an accountable owner decides, and I put the definition in a shared, tested model.

**Trap:** treating it as a technical problem.

## Links

- Entities, Relationships and Cardinality
- DDL and DML
