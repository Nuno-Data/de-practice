# Schema Evolution

## Summary

Schema evolution changes data structure while keeping consumers safe. Prefer **compatible changes, explicit versions and staged migrations**.

## Key Concepts

| Change | Usual risk |
|---|---|
| Add optional field | Low |
| Add required field | Existing data may fail |
| Widen type | Depends on consumers |
| Rename field | Breaking unless aliased |
| Remove field | Breaking for users of it |
| Change meaning | Breaking even if type stays the same |

- **Backward compatible:** a new reader can read old data
- **Forward compatible:** an old reader can read new data
- **Expand and contract:** add, migrate, switch, then remove

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Event schemas | Glue Schema Registry | Pub/Sub schemas |
| Warehouse evolution | Redshift ALTER TABLE | BigQuery schema updates |
| Lake tables | Iceberg with Glue | Iceberg with Lakehouse |

## Examples

**SQL: expand and contract**

```sql
CREATE TABLE customers (id INTEGER PRIMARY KEY, full_name TEXT);
INSERT INTO customers VALUES (1, 'Ana Silva');
ALTER TABLE customers ADD COLUMN display_name TEXT;
UPDATE customers SET display_name = full_name WHERE display_name IS NULL;
CREATE VIEW customers_v1 AS SELECT id, full_name FROM customers;
CREATE VIEW customers_v2 AS SELECT id, display_name FROM customers;
SELECT v1.full_name, v2.display_name FROM customers_v1 AS v1 JOIN customers_v2 AS v2 ON v2.id = v1.id;
```

**Result:** both versions show Ana Silva. Remove the old field only after users move.

**Python: read two versions**

```python
def read(event):
    if event["version"] == 1:
        return {"id": event["id"], "display_name": event["name"]}
    if event["version"] == 2:
        return {"id": event["id"], "display_name": event["display_name"]}
    raise ValueError("unsupported version")

print(read({"version": 1, "id": 1, "name": "Ana"}))
print(read({"version": 2, "id": 1, "display_name": "Ana"}))
```

**Output:** the same internal record for both versions

**Python: detect drift**

```python
expected = {"id": "int", "city": "str"}
actual = {"id": "str", "city": "str", "new": "str"}
print({
    "missing": sorted(expected.keys() - actual.keys()),
    "extra": sorted(actual.keys() - expected.keys()),
    "changed": sorted(k for k in expected.keys() & actual.keys() if expected[k] != actual[k]),
})
```

**Output:** {'missing': [], 'extra': ['new'], 'changed': ['id']}

**Python: use a default for an optional field**

```python
old_event = {"id": 1}
print({"channel": "unknown", **old_event})
```

**Output:** {'channel': 'unknown', 'id': 1}

## Common Pitfalls

- Assuming an added field is always safe
- Changing meaning without changing a version
- Automatically accepting every inferred type
- Removing an old field before checking usage

## Interview Questions

**1. Backward or forward compatibility?**

Backward means new readers handle old data. Forward means old readers handle new data.

**2. How do you rename a field safely?**

Add the new one, support both, backfill, move consumers, then remove the old one.

**3. What should happen on unexpected drift?**

Follow the contract: accept, quarantine or stop with an actionable alert.

## Links

- Schema Registry
- DDL and DML
