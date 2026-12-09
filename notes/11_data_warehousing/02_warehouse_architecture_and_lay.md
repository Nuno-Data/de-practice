# Warehouse Architecture and Layers

## Summary

Layers separate **source preservation, cleaning, integration and business use**. Each should have a clear contract and owner.

## Key Concepts

| Layer | Purpose | Typical users |
|---|---|---|
| Landing or raw | Preserve source input | Engineers |
| Staging | Types, names and deduplication | Engineers |
| Integration | Shared business entities | Engineers |
| Marts | Business-ready models | Analysts |
| Semantic | Approved metrics | BI users and applications |

- More layers are useful only when they reduce risk or duplication
- Raw does not mean unsecured
- Control access at each layer

## Deep Dive

**A layer is a promise**

The useful question about a layer is not its name but what a reader may assume. Raw promises: exactly what the source sent, with time and origin. Staging promises: correct types, clear names, one row per source key and version. Integration promises: entities agreed between sources. Marts promise: business meaning, tested, documented, stable. If two layers promise the same thing, remove one.

**Why raw must stay raw**

Suppose a parsing rule changed all negative amounts to positive, and you notice after three months. With untouched raw data you fix the code and rebuild. Without it you ask the source for three months, which may no longer exist. Raw is insurance. Add only technical columns: load time, file name, batch ID, source position. Keep types loose, often strings or JSON, so a strange value does not stop arrival.

**Retention and privacy of raw**

Insurance conflicts with deletion duties. Decide the retention per source, mask or tokenize personal fields on arrival when possible, and keep a list of where a person's data lives so deletion can reach raw too. "We keep everything forever" is a bad answer today.

**What belongs in staging and what does not**

Renaming, types, trimming, time zone, deduplication and simple flags: yes. Joins between sources, business filters and aggregation: no. One staging model per source table gives a clear place to look when something is wrong. The moment staging filters out test customers, someone needing them must go around it, and two paths exist.

**Integration is the difficult middle**

Here customers are matched, currencies converted and order states unified. It is where most business disagreement appears, so document decisions. In a small company staging can feed marts directly. Add integration models when two marts repeat the same join.

**Where does time get spent?**

Suppose a pipeline has 300 tables. Rebuilding everything daily takes 5 hours. Staging as views costs nothing to build and is paid on every read. Facts as incremental tables pay once per change. A typical choice is views for staging, tables for dimensions, incremental tables for large facts. Measure, since a chain of six views hides a heavy query that runs for every dashboard.

**Publishing safely**

Readers must never see half a load. Options: build a new table and swap the name, write in a transaction, or repoint a view. All models of one business subject should change together, otherwise the order fact is new and the customer dimension old, and joins lose rows. Write, audit, publish is the name for build aside, test, then switch.

**Contracts between layers**

At each border check row counts, sums and keys. Not every count should be equal: deduplication reduces, joins must not multiply. State the expected relation: staging rows equal distinct raw keys, fact rows equal staging lines, mart revenue equals fact revenue. Three checks like these find most errors.

**Access by layer**

Raw: the loading service writes, few engineers read. Staging: the transformation service. Marts: analysts and BI read. Nobody writes by hand. If analysts read staging, every renaming becomes a breaking change that you did not announce.

**Names are architecture**

A predictable name such as stg_shop__orders or fct_orders tells origin and promise. A team that calls tables orders_final_v2 has no layers, whatever the diagram shows.

**Publish with a swap**

```sql
CREATE SCHEMA IF NOT EXISTS pub;
CREATE OR REPLACE TABLE pub.sales_v1 AS SELECT 1 AS id, 10 AS amount;
CREATE OR REPLACE VIEW pub.sales AS SELECT * FROM pub.sales_v1;
CREATE OR REPLACE TABLE pub.sales_v2 AS SELECT * FROM (VALUES (1, 10), (2, 15)) AS t(id, amount);
SELECT COUNT(*) = COUNT(DISTINCT id) AND MIN(amount) >= 0 AS safe FROM pub.sales_v2;
CREATE OR REPLACE VIEW pub.sales AS SELECT * FROM pub.sales_v2;
SELECT COUNT(*), SUM(amount) FROM pub.sales;
```

**Result:** safe is true, then 2 rows and 25

**Find a join that multiplies**

```sql
CREATE OR REPLACE TABLE o AS SELECT * FROM (VALUES (1, 100), (2, 50)) AS t(id, amount);
CREATE OR REPLACE TABLE pay AS SELECT * FROM (VALUES (1, 60), (1, 40), (2, 50)) AS t(order_id, paid);
SELECT COUNT(*) AS n, SUM(amount) AS wrong FROM o JOIN pay ON id = order_id;
SELECT COUNT(*) AS n, SUM(amount) AS correct
FROM o JOIN (SELECT order_id, SUM(paid) AS paid FROM pay GROUP BY order_id) AS p ON id = order_id;
```

**Result:** 3 rows and 250 is wrong. 2 rows and 150 is correct.

## AWS and GCP

| Layer | AWS | GCP |
|---|---|---|
| Raw | S3 or Redshift | Cloud Storage or BigQuery |
| Transform | Redshift SQL, Glue, dbt | BigQuery SQL, Dataform, dbt |
| Mart | Redshift schemas | BigQuery datasets |
| Semantic | BI tool or dbt semantic layer | Looker or dbt semantic layer |

## Examples

**SQL: build layers**

```sql
CREATE SCHEMA raw;
CREATE SCHEMA staging;
CREATE SCHEMA marts;
CREATE TABLE raw.orders AS SELECT * FROM (VALUES
    ('1', ' Porto ', '50', 1), ('1', 'Porto', '55', 2), ('2', 'LISBON', '20', 1)
) AS t(id, city, total, version);
CREATE VIEW staging.orders AS
SELECT CAST(id AS INTEGER) AS id, LOWER(TRIM(city)) AS city, CAST(total AS DECIMAL(10, 2)) AS total
FROM raw.orders
QUALIFY ROW_NUMBER() OVER (PARTITION BY id ORDER BY version DESC) = 1;
CREATE TABLE marts.city_sales AS
SELECT city, SUM(total) AS revenue FROM staging.orders GROUP BY city;
SELECT * FROM marts.city_sales ORDER BY city;
```

**Result:** lisbon 20.00, porto 55.00

**SQL: trace counts through layers**

```sql
SELECT (SELECT COUNT(*) FROM raw.orders) AS raw_rows,
       (SELECT COUNT(*) FROM staging.orders) AS staging_rows,
       (SELECT COUNT(*) FROM marts.city_sales) AS mart_rows;
```

**Result:** 3, 2, 2. The change from 3 to 2 is the removed older version.

**SQL: reconcile the total**

```sql
SELECT (SELECT SUM(total) FROM staging.orders) = (SELECT SUM(revenue) FROM marts.city_sales) AS balanced;
```

**Result:** true

## Common Pitfalls

- Adding layers with no responsibility
- Letting dashboards query raw tables
- Hiding business rules in several layers
- Having no reconciliation between layers

## Interview Questions

**1. Why use layers?**

To separate responsibilities, preserve input and make changes testable.

**2. Where do business rules belong?**

In shared integration or mart models, not repeated in dashboards.

**3. What is a semantic layer?**

A governed definition of business metrics and relationships.

## Interview Answers in Depth

**Walk me through the layers of your warehouse.**

**Strong answer:** I describe each by its promise: raw is unchanged and recoverable, staging is typed and deduplicated per source, integration unifies entities, marts serve business questions, and metrics are defined once above them. At each border I test counts, keys and totals. Access widens only toward the marts.

**Follow-up: is every layer necessary?** No. Raw and tested marts are the minimum. I add the middle when logic repeats.

**A report is wrong. How do layers help?**

**Strong answer:** I compare the same number at mart, fact, staging and raw until it differs. The border where it changes contains the fault. I fix it, rebuild from raw and add a test there.

**How do readers avoid seeing half-loaded data?**

**Strong answer:** Build aside, test, then publish in one switch for all related tables. If tests fail the old version stays and an alert goes out.

**Trap:** truncating and loading the published table in separate transactions.

## Links

- Zones and Medallion Architecture
- Project Structure: Staging, Intermediate, Marts
