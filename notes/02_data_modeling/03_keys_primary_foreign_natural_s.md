# Keys: Primary, Foreign, Natural, Surrogate

## Summary

Keys **identify rows and connect tables**. Good keys are unique, stable and required.

## Key Concepts

| Key | Meaning | Example |
|---|---|---|
| Primary | Chosen row identifier | customer_id |
| Foreign | Reference to another key | orders.customer_id |
| Candidate | Could be the primary key | customer_id, email |
| Natural | Has business meaning | Country code |
| Surrogate | Created by the data system | customer_key |
| Composite | Uses several columns | order_id + line_number |

- A **business key** identifies something in the source system
- Warehouses may use surrogate keys to keep several versions of one business entity
- Many analytical platforms do not enforce all declared keys, so test them

## Deep Dive

**A key is a promise about identity**

Declaring a key says: whenever these values are equal, we are talking about the same thing, and whenever they differ, we are not. Both halves matter. A key that is too wide lets the same thing appear twice. A key that is too narrow merges different things. Most duplicate and lost-row bugs are broken promises of one kind or the other.

**What makes a good key**

1. Unique now and in the future
1. Never null
1. Stable for the life of the thing
1. Known at the moment the row is created
1. As small as reasonable

Email fails stability. A name fails uniqueness. A national number may be missing for foreigners, may be corrected, and is sensitive. A tax number may be reused after a merger. Natural keys look attractive because they mean something, and that is also why they change: meaning changes.

**Natural and surrogate are partners, not enemies**

A surrogate key solves stability and joins. It does not solve identity. If you add an automatic number to a table and have no unique rule on the business key, you can insert the same customer twice and both rows will have perfect primary keys. The professional pattern is both: a surrogate for joins, and a unique constraint or test on the natural key, which is the real identity.

**Where surrogate keys come from**

| Method | Strength | Weakness |
|---|---|---|
| Sequence or identity | Small, ordered, fast | Needs a central generator, differs between environments |
| Random UUID | Generated anywhere | Large, and random inserts can hurt ordered indexes |
| Time-ordered UUID | Generated anywhere and roughly ordered | Still larger, and reveals approximate time |
| Hash of the business key | Reproducible and parallel | Needs consistent inputs, and cannot be reversed |

In distributed pipelines, hash keys are popular because any job can compute the same key without asking a central service. Full reloads then produce identical keys. Be careful with inputs: separators between parts, trimming, casing, nulls and data types must be fixed forever. Joining 'a' and 'bc' without a separator gives the same text as 'ab' and 'c'.

**Are hash collisions a real risk?**

For a good 128-bit hash, the chance of any collision among a billion keys is so small that other errors dominate. For a 64-bit hash, with n keys, the chance is roughly n squared divided by 2 to the power of 65. At 100 million keys that is about 0.03 percent, and at 5 billion it is about one half. So 64 bits is fine for modest tables and a risk for huge ones. Being able to estimate this is impressive in an interview.

**Composite keys**

An order line identified by order and line number is natural and clear. Composite keys become heavy when they must be repeated in many child tables, and every join needs all parts. Forgetting one part in a join is a classic multiplication bug. Dimensional models usually replace them by one surrogate in dimensions, and keep the composite as the declared grain of facts.

**Source system is part of the identity**

Customer 7 in the shop and customer 7 in the CRM are different until proven the same. When you integrate sources, the key must include the source. Deciding that two records are the same person is a separate process called entity resolution or master data management. It produces a mapping from source keys to one master identity, and it must be able to undo a wrong match.

**Foreign keys in analytical systems**

In OLTP databases, a foreign key blocks orphans. Many warehouses accept the declaration but do not check it, partly because checking during massive parallel loads is expensive. You therefore test relationships in the pipeline. Declared keys can still help the optimizer remove joins, which means a false declaration can produce a wrong answer instead of an error.

**Keys and slowly changing history**

With Type 2 history there are three identifiers: the natural key of the customer, a durable key that stays the same for all versions, and the surrogate key of one version. Counting the surrogate counts versions. Counting the durable key counts customers. Facts normally store the version key, and sometimes the durable key too, which makes both historical and current views easy.

**Estimate collision risk**

```python
def collision_probability(keys, bits):
    import math
    return -math.expm1(-keys * (keys - 1) / 2 / 2 ** bits)

print(f"{collision_probability(100_000_000, 64):.5f}")
print(f"{collision_probability(5_000_000_000, 64):.2f}")
print(collision_probability(1_000_000_000, 128) < 1e-18)
```

**Output:** 0.00027, then 0.49, then True

## AWS and GCP

| Platform | Primary and foreign keys |
|---|---|
| AWS RDS and Aurora | Enforced by the relational engine when configured |
| AWS Redshift | Informational, not enforced |
| GCP Cloud SQL and AlloyDB | Enforced by the relational engine when configured |
| GCP BigQuery | Declared as NOT ENFORCED |

Redshift and BigQuery can use declared keys when planning queries, so invalid keys may produce incorrect results. Test them in the pipeline.

## Examples

**SQL: separate business and surrogate keys**

```sql
CREATE TABLE dim_customer (
    customer_key INTEGER PRIMARY KEY,
    customer_id TEXT NOT NULL,
    source_system TEXT NOT NULL,
    name TEXT NOT NULL,
    UNIQUE (source_system, customer_id)
);
INSERT INTO dim_customer VALUES (101, '7', 'shop', 'Ana'), (102, '7', 'crm', 'Rui');
SELECT customer_key, source_system, customer_id FROM dim_customer ORDER BY customer_key;
```

**Result:** ID 7 can exist safely in two source systems. A dimension that keeps history would also need version dates in the unique key.

**SQL: test for duplicates, nulls and orphans**

```sql
CREATE TABLE stg_customers (customer_id INTEGER);
CREATE TABLE stg_orders (order_id INTEGER, customer_id INTEGER);
INSERT INTO stg_customers VALUES (1), (2), (2), (NULL);
INSERT INTO stg_orders VALUES (10, 1), (11, 99);

SELECT customer_id, COUNT(*) FROM stg_customers
WHERE customer_id IS NOT NULL
GROUP BY customer_id HAVING COUNT(*) > 1;

SELECT COUNT(*) AS null_keys FROM stg_customers WHERE customer_id IS NULL;

SELECT o.order_id
FROM stg_orders AS o
LEFT JOIN stg_customers AS c ON c.customer_id = o.customer_id
WHERE c.customer_id IS NULL;
```

**Result:** duplicate ID 2, one null key, and orphan order 11

**Python: make a deterministic key**

```python
import hashlib, json

def make_key(*parts):
    text = json.dumps(parts, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()

print(make_key("shop", "7") == make_key("shop", "7"))
print(make_key("ab", "c") == make_key("a", "bc"))
```

**Output:** True, then False

## Common Pitfalls

- Using an email address as an unchanging identifier
- Forgetting the source system when merging IDs
- Concatenating key parts without a safe separator
- Assuming a surrogate key prevents duplicate business entities

## Interview Questions

**1. Natural or surrogate key?**

Natural keys carry business meaning. Surrogates are stable internal identifiers. Often keep both.

**2. What does a foreign key protect?**

Referential integrity, when the database enforces it.

**3. Why use surrogate keys in dimensions?**

To support history, combine sources and isolate facts from source key changes.

## Interview Answers in Depth

**Surrogate or natural key?**

**Strong answer:** Usually both. The natural key defines identity, and I enforce or test its uniqueness. The surrogate is a stable, compact join key that protects me from source changes, lets me combine sources and supports history. In a small operational table with a truly stable code, such as an ISO country code, the natural key alone is fine.

**Trap:** saying a surrogate key prevents duplicates. It does not.

**Sequence, UUID or hash for a data warehouse?**

**Strong answer:** With one loader, sequences are compact, but they differ between rebuilds and environments. Hash keys are deterministic and can be generated in parallel, which suits rebuildable models. Random UUIDs suit distributed creation when there is no business key, but they are larger and not reproducible. I would choose hash keys for dbt-style models, with 128 bits and a documented normalization.

**Follow-up: what breaks hash keys?** Changing the normalization, casts or null rules changes every key, so I version those rules and rebuild together.

**How do you find the key of an undocumented table?**

**Strong answer:** I profile: row count, distinct counts and nulls per column, then combinations suggested by names. I verify uniqueness over time and not only today, look at how other tables reference it, and confirm with the owner. Then I add tests, because a key inferred from data is a hypothesis.

**The same customer exists in three systems. How do you handle it?**

**Strong answer:** I keep every source key with its system, normalize attributes, match first on strong identifiers, and then use scored rules with a review zone. I store the mapping with confidence and history, so a wrong match can be reversed. I never overwrite the source identity.

## Links

- Slowly Changing Dimensions
- Types of Data Tests
