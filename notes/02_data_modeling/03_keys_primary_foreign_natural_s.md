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

## Links

- Slowly Changing Dimensions
- Types of Data Tests
