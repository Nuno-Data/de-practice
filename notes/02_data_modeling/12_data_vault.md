# Data Vault

## Summary

Data Vault separates **business keys**, **relationships** and **descriptive history**. It is designed for auditable integration from changing source systems, usually before dimensional marts.

## Key Concepts

| Component | Stores | Example |
|---|---|---|
| Hub | Unique business keys | Customer ID |
| Link | Relationships between keys | Customer and order |
| Satellite | Attributes and history | Customer name and city |

- **Hash keys** help load parts independently
- **Hash differences** help detect changed attributes
- **Load date** and **record source** support auditing
- The raw vault preserves source meaning, while the business vault holds derived rules
- Point-in-time and bridge tables can simplify queries

## Deep Dive

**The problem it was designed for**

Imagine integrating twenty source systems whose structures change every month, with auditors who ask what you knew on a certain day. In a normalized warehouse, a new source attribute or relationship means altering tables that everything depends on. In a dimensional one, it may mean reloading large dimensions. Data Vault answers with a structure in which you almost only add: new tables and new rows, rarely changes to existing ones.

**Separate what changes at different speeds**

The idea is to split an entity by stability. Its identity almost never changes: that is the **hub**. Its relationships change sometimes: those are the **links**. Its descriptions change often: those are the **satellites**. A new attribute becomes a new satellite or a new column in one satellite. A new source becomes another satellite on the same hub. Nothing else has to move. If you remember why they are separated, you can derive the rest.

**Hubs in practice**

A hub contains the business key, a hash of it, a load time and the record source. Nothing descriptive. The hardest decision is the business key itself: it must mean the same thing across systems. If one system's customer is a person and another's is a household, they are different hubs, however similar the names look. A wrong hub is the most expensive mistake in this method.

**Links: relationships as first-class, many-to-many by nature**

A link stores the combination of hub keys. Because it is structurally many-to-many, a change of business rule, such as orders that may now have two customers, does not require a structural change. The price is that the link does not say which relationship is currently valid. You need an effectivity satellite on it, recording when the relationship began and ended. Forgetting this is common, and then old and new relationships appear to be true together.

**Satellites: history by inserts**

When attributes change, a new row is inserted with a new load time. Nothing is updated. The end of a version is derived from the next row. Changes are detected by comparing a hash of the attributes, called the hash difference. Split satellites by source, so that two systems that disagree are both preserved, and by rate of change, so that a fast attribute does not force copies of slow ones.

**Why hash keys**

Keys computed from business keys mean that hubs, links and satellites can be loaded in parallel, without looking up sequence numbers in each other. In distributed systems this removes a whole chain of dependencies. The cost is wider keys and the strict need for one standard for trimming, casing, separators and nulls. If two jobs normalize differently, the same customer gets two hubs.

**Raw vault and business vault**

The raw vault stores what the sources said, without business interpretation, so it can be audited and rebuilt. The business vault adds derived data: cleaned values, matched identities, calculated rules. Keeping them apart answers two different questions: what did the source send, and what do we believe?

**Why it feels painful to query**

To describe a customer with orders you may join a hub, several satellites, a link and another hub, each with a latest-version condition. That is why business users should never query it. Point-in-time tables precompute which satellite version was valid at each snapshot date. Bridge tables precompute paths across links. Information marts, usually dimensional, are what people see.

**What it gives and what it takes**

| You gain | You pay |
|---|---|
| Auditability | Many more tables |
| Parallel loading | Strict standards and automation |
| Easy addition of sources | Extra marts for every use |
| Full history by design | More joins and skills |

Without code generation or a framework, hand-writing hundreds of similar loads is error-prone. Teams that succeed treat it as a pattern to automate.

**When not to use it**

With one or two stable sources, a small team, or a need for quick analytical value, staging plus dimensional models are simpler and sufficient. Choosing Data Vault to look enterprise-grade is a mistake that interviewers like to hear you reject with reasons.

**How it supports erasure**

Insert-only history conflicts with the right to erasure. A usual solution is to place personal attributes in their own satellites, so that they can be deleted or encrypted per person while the structure and non-personal history stay. Business keys that are themselves personal, such as a tax number, make this much harder, which is another reason to choose keys carefully.

**Rebuild the state as of a date**

```sql
CREATE TABLE sat AS SELECT * FROM (VALUES ('hc7', DATE '2026-01-01', 'Porto'), ('hc7', DATE '2026-03-01', 'Lisbon'), ('hc8', DATE '2026-02-01', 'Faro')) AS t(customer_hk, load_date, city);

SELECT customer_hk, city FROM sat
WHERE load_date <= DATE '2026-02-15'
QUALIFY ROW_NUMBER() OVER (PARTITION BY customer_hk ORDER BY load_date DESC) = 1
ORDER BY customer_hk;
```

**Result:** hc7 Porto and hc8 Faro, which is exactly what was known on February 15.

## AWS and GCP

| Layer | AWS | GCP |
|---|---|---|
| Raw history | S3, Redshift | Cloud Storage, BigQuery |
| Vault loading | Glue, Redshift SQL, dbt | Dataflow, BigQuery SQL, Dataform, dbt |
| Dimensional marts | Redshift | BigQuery |

## Examples

**SQL: create and load a small vault**

```sql
CREATE TABLE hub_customer (
    customer_hk TEXT PRIMARY KEY, customer_id TEXT NOT NULL UNIQUE,
    load_date TEXT NOT NULL, record_source TEXT NOT NULL
);
CREATE TABLE hub_order (
    order_hk TEXT PRIMARY KEY, order_id TEXT NOT NULL UNIQUE,
    load_date TEXT NOT NULL, record_source TEXT NOT NULL
);
CREATE TABLE link_customer_order (
    link_hk TEXT PRIMARY KEY,
    customer_hk TEXT NOT NULL REFERENCES hub_customer (customer_hk),
    order_hk TEXT NOT NULL REFERENCES hub_order (order_hk),
    load_date TEXT NOT NULL, record_source TEXT NOT NULL
);
CREATE TABLE sat_customer (
    customer_hk TEXT NOT NULL REFERENCES hub_customer (customer_hk),
    load_date TEXT NOT NULL, hash_diff TEXT NOT NULL, city TEXT,
    record_source TEXT NOT NULL, PRIMARY KEY (customer_hk, load_date)
);
INSERT INTO hub_customer VALUES ('hc7', '7', '2026-01-01', 'shop');
INSERT INTO hub_order VALUES ('ho10', '10', '2026-01-01', 'shop');
INSERT INTO link_customer_order VALUES ('l1', 'hc7', 'ho10', '2026-01-01', 'shop');
INSERT INTO sat_customer VALUES
    ('hc7', '2026-01-01', 'a', 'Porto', 'shop'),
    ('hc7', '2026-03-01', 'b', 'Lisbon', 'shop');
```

The short hash values are placeholders to keep the example readable.

**SQL: get the latest customer attributes**

```sql
WITH ranked AS (
    SELECT s.*, ROW_NUMBER() OVER (
        PARTITION BY customer_hk ORDER BY load_date DESC
    ) AS rn
    FROM sat_customer AS s
)
SELECT h.customer_id, r.city
FROM hub_customer AS h
JOIN ranked AS r ON r.customer_hk = h.customer_hk AND r.rn = 1;
```

**Result:** customer 7, Lisbon

**Python: create a hash difference**

```python
import hashlib, json

def hash_diff(record):
    text = json.dumps(record, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()

old = {"city": "Porto", "segment": "retail"}
same = {"segment": "retail", "city": "Porto"}
new = {"city": "Lisbon", "segment": "retail"}
print(hash_diff(old) == hash_diff(same), hash_diff(old) == hash_diff(new))
```

**Output:** True False

## Common Pitfalls

- Exposing the raw vault directly to business users
- Choosing unstable business keys
- Hashing inconsistent nulls, spacing or casing
- Using Data Vault when a simple model would work

## Interview Questions

**1. What are hubs, links and satellites?**

Business keys, relationships, and descriptive history.

**2. Why use Data Vault?**

For auditable history and flexible integration across many changing sources.

**3. Why add dimensional marts?**

They are usually easier for people and BI tools to query.

## Interview Answers in Depth

**Explain Data Vault to someone who knows star schemas.**

**Strong answer:** A star is designed for reading, a vault for integrating and auditing. Hubs hold business keys, links hold relationships, satellites hold descriptive history. Loads are insert-only and can run in parallel with hash keys. Adding a source usually means adding tables, not changing them. Users then get dimensional marts built from it. It is an integration layer, not a presentation layer.

**Follow-up: what is the difference between raw and business vault?** Raw stores source facts without interpretation. Business vault stores derived rules and matches.

**Trap:** proposing that analysts query the raw vault.

**When would you recommend against Data Vault?**

**Strong answer:** When there are few stable sources, modest audit needs, a small team or no automation. Then staging and dimensional models deliver faster. I would reconsider when sources multiply, structures change often or regulation demands full traceability.

**Two sources disagree on a customer's address. How does a vault handle it?**

**Strong answer:** Both are stored in separate satellites on the same hub, with source and load time. Nothing is lost. A business rule in the business vault or mart decides which to show, and that rule can be changed without reloading the sources.

**What are the risks of hash keys?**

**Strong answer:** Inconsistent normalization, collisions if the hash is too short, wider joins, and the impossibility of reversing them. I fix one standard, test it, use enough bits, and keep the business key in the hub.

## Links

- Slowly Changing Dimensions
- Inmon vs Kimball
