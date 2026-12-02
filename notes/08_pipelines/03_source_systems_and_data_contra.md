# Source Systems and Data Contracts

## Summary

Understand how a source creates, changes and deletes data before ingesting it. A **data contract** makes expectations between producers and consumers explicit.

## Key Concepts

| Contract area | Example |
|---|---|
| Schema | Fields, types and required values |
| Meaning | Definition of an active order |
| Quality | Unique order ID |
| Freshness | Available by 08:00 |
| Compatibility | Rules for changes |
| Ownership | Team and support path |
| Privacy | Classification and allowed use |

- Profile real data because documentation may be incomplete
- Validate at the boundary and version breaking changes

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Event schema | Glue Schema Registry | Pub/Sub schemas |
| Catalog | Glue Data Catalog | Knowledge Catalog |
| Quality checks | Glue Data Quality | Knowledge Catalog data quality features |

## Examples

**Python: check a contract**

```python
contract = {"id": (int, True), "email": (str, True), "city": (str, False)}

def violations(row):
    errors = [f"unexpected:{name}" for name in row if name not in contract]
    for name, (kind, required) in contract.items():
        if row.get(name) is None:
            if required:
                errors.append(f"missing:{name}")
        elif type(row[name]) is not kind:
            errors.append(f"type:{name}")
    return errors

print(violations({"id": "1", "city": "Porto", "extra": True}))
```

**Output:** ['unexpected:extra', 'type:id', 'missing:email']

**Python: classify a schema change**

```python
def change_type(old, new):
    removed = old.keys() - new.keys()
    changed = {name for name in old.keys() & new.keys() if old[name]["type"] != new[name]["type"]}
    required = {name for name in new.keys() - old.keys() if new[name]["required"]}
    return "breaking" if removed or changed or required else "compatible"

old = {"id": {"type": "int", "required": True}}
print(change_type(old, old | {"city": {"type": "str", "required": False}}))
print(change_type(old, old | {"email": {"type": "str", "required": True}}))
```

**Output:** compatible, then breaking. Real rules depend on readers and writers.

**SQL: profile a source**

```sql
CREATE TABLE source_customers (id INTEGER, email TEXT, updated_at TEXT);
INSERT INTO source_customers VALUES (1, 'ana@example.com', '2026-01-02'), (2, NULL, '2026-01-01'), (2, 'rui@example.com', '2026-01-03');
SELECT COUNT(*) AS row_count, COUNT(DISTINCT id) AS ids,
       SUM(CASE WHEN email IS NULL THEN 1 ELSE 0 END) AS missing_email,
       MAX(updated_at) AS latest
FROM source_customers;
```

**Result:** 3 rows, 2 IDs, 1 missing email, latest 2026-01-03

## Common Pitfalls

- Assuming a source key never changes
- Ignoring deletes and late updates
- Writing a contract with no owner or enforcement
- Checking types but not meaning

## Interview Questions

**1. What is in a data contract?**

Schema, meaning, quality, freshness, compatibility, privacy and ownership.

**2. What would you ask a source owner?**

Keys, volume, updates, deletes, history, limits, quality, privacy and support.

**3. What is a breaking change?**

A change that existing producers or consumers cannot handle safely.

## Links

- Schema Validation and Data Contracts
- Schema Evolution
