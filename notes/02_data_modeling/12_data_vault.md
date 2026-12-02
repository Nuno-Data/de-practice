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

## Links

- Slowly Changing Dimensions
- Inmon vs Kimball
