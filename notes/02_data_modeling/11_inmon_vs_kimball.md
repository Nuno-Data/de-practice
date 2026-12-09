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

## Deep Dive

**Two answers to the same fear**

Both approaches fear the same thing: a company where every department has its own numbers. Inmon's answer is to integrate first. Build one normalized, enterprise-wide, historical store, and feed every mart from it. Kimball's answer is to agree on shared dimensions and deliver business processes one at a time, so that the marts together form the warehouse. One places consistency in a central model, the other in shared, conformed dimensions.

**Follow a single order through both**

In an Inmon design, the order from the shop is loaded, cleaned and integrated into normalized tables: party, party role, order, order line, product. History is kept there. From this store, a sales mart is produced as a star. In a Kimball design, the order is cleaned in a staging area that users do not see, and loaded into an order-line fact with conformed customer, product and date dimensions. History is kept in the dimensions and in atomic facts. The user may see the same star at the end. The difference is where integration and history live, and what must exist before the first report.

**What each one is really good at**

Inmon is strong when many sources describe the same entities differently, when requirements will change in unpredictable ways, and when audit demands a neutral record. Because the central model is not shaped for any report, new marts can be derived later without going back to the sources. Kimball is strong when value must appear quickly, when the questions are known, and when the people who use the data are involved. Users recognize the model.

**What each one costs**

| Cost | Inmon | Kimball |
|---|---|---|
| Before first value | High | Low to medium |
| Skills | Enterprise data modeling | Process and dimensional modeling |
| Adding a source | Fits into the central model | May require changing conformed dimensions |
| Risk | A long project with nothing delivered | Departments stop conforming |
| Typical failure | Perfect model, no users | Many stars, no shared truth |

Each failure is organizational, not technical. A central team without delivery pressure fails one way, and independent teams without agreement fail the other.

**Common misrepresentations**

It is wrong to say that Kimball means independent data marts: conformed dimensions are the heart of the method. It is wrong to say that Inmon forbids dimensional models: his marts are often dimensional. And it is wrong to say top-down is slow by nature: an enterprise model can be built incrementally, subject by subject.

**What modern platforms changed**

Cheap storage lets us keep all raw data, which reduces the fear of losing information and weakens one argument for a heavy central model. Cheap compute and tools such as dbt let us rebuild models from raw when definitions change. Fast columnar engines make wide tables practical. What did not change is the need to agree what a customer is. No platform solves that.

**The layered compromise most teams use**

1. Raw: source data preserved
1. Staging: cleaned and typed, one model per source entity
1. Integration: shared entities and resolved identities, sometimes normalized or Data Vault
1. Marts: dimensional facts and conformed dimensions
1. Semantic: approved metrics

This combines an Inmon-like integration layer with Kimball-like presentation. How heavy the integration layer should be depends on how many sources overlap. With one main source it can be thin. After several company acquisitions it is the most important layer.

**How to decide in a real company**

Ask how many sources describe the same entities, how stable the questions are, how strict the audit is, how large and skilled the team is, and how soon value is needed. Then deliver a first process end to end, while designing its key dimensions as if the whole company would use them. That gives you delivery without giving up integration.

**Measure whether integration is needed**

```sql
CREATE TABLE crm AS SELECT * FROM (VALUES ('ana@x.com'), ('rui@x.com'), ('eva@x.com')) AS t(email);
CREATE TABLE shop AS SELECT * FROM (VALUES ('ANA@x.com'), ('rui@x.com'), ('ivo@x.com')) AS t(email);

SELECT COUNT(*) FILTER (WHERE s.email IS NOT NULL) AS in_both, COUNT(*) FILTER (WHERE s.email IS NULL) AS only_crm
FROM crm AS c LEFT JOIN shop AS s ON LOWER(s.email) = LOWER(c.email);
```

**Result:** 2 in both and 1 only in the CRM. High overlap with small differences, here letter case, is a sign that an integration layer will pay off.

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

## Interview Answers in Depth

**Compare Inmon and Kimball.**

**Strong answer:** Inmon builds an integrated, normalized enterprise warehouse first and derives marts from it. Kimball builds dimensional models per business process, connected by conformed dimensions. Inmon gives a neutral, auditable integration layer but takes more upfront work. Kimball gives early, usable value but depends on discipline in conforming. In practice I often use an integration layer with dimensional marts, with its weight depending on how many sources overlap.

**Trap:** saying Kimball is bottom-up silos. That ignores conformed dimensions.

**Which would you choose for a startup with one application database?**

**Strong answer:** A light staging layer and dimensional marts. With one main source, a heavy integration model adds cost without benefit. I would still keep raw data and design customer and product as shared dimensions, so growth does not force a rewrite.

**Follow-up: and for a bank after three acquisitions?** Integration is the hard problem and audit matters, so I would invest in an integrated historical layer, possibly Data Vault, and publish dimensional marts from it incrementally.

**How do you prevent marts from diverging?**

**Strong answer:** Shared conformed dimensions with owners, metric definitions in one place, tests that compare marts, and a review for new models. I also make the right way easy, because teams build their own copies when the shared one is slow or incomplete.

## Links

- Dimensional Modeling (Kimball)
- Data Marts
