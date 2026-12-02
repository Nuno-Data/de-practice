# Schema Registry

## Summary

A schema registry stores and checks event schemas. It helps producers and consumers **change independently without breaking compatibility**.

## Key Concepts

| Mode | Meaning |
|---|---|
| Backward | New reader can read old data |
| Forward | Old reader can read new data |
| Full | Both directions |
| Transitive | Compare with all required previous versions |
| None | No compatibility check |

- Avro, Protobuf and JSON Schema have different rules
- Serialized messages often contain a schema ID
- Schema validity does not prove business correctness

## AWS and GCP

| Platform | Registry notes |
|---|---|
| AWS | Glue Schema Registry integrates with supported streaming clients |
| GCP Managed Service for Apache Kafka | Compatible registry API with Avro and Protobuf; JSON Schema was not listed as supported |
| GCP Pub/Sub | Pub/Sub schemas are a separate feature |

## Examples

**Python: resolve an old record with a default**

```python
fields = {"id": None, "city": "unknown"}

def read(record):
    missing = [name for name, default in fields.items() if name not in record and default is None]
    if missing:
        raise ValueError(missing)
    return {name: record.get(name, default) for name, default in fields.items()}

print(read({"id": 1}))
```

**Output:** {'id': 1, 'city': 'unknown'}

**Python: check a simplified backward rule**

```python
def backward(old, new):
    for name, field in new.items():
        if name not in old and "default" not in field:
            return False
        if name in old and field["type"] != old[name]["type"]:
            return False
    return True

old = {"id": {"type": "int"}}
print(backward(old, old | {"city": {"type": "string", "default": "unknown"}}))
print(backward(old, old | {"email": {"type": "string"}}))
```

**Output:** True, then False. Real Avro resolution has more rules.

**Python: schema ID envelope (demonstration)**

```python
import json, struct

payload = struct.pack(">bI", 0, 42) + json.dumps({"id": 1}).encode()
magic, schema_id = struct.unpack(">bI", payload[:5])
print(magic, schema_id, json.loads(payload[5:]))
```

**Output:** 0 42 {'id': 1}. Use the registry's serializer for real messages.

**Avro schema**

```text
{
  "type": "record",
  "name": "Order",
  "namespace": "example.sales",
  "fields": [
    {"name": "id", "type": "long"},
    {"name": "channel", "type": ["null", "string"], "default": null}
  ]
}
```

## Common Pitfalls

- Automatically registering production schemas
- Changing meaning while keeping the same type
- Assuming compatibility modes work identically in every registry
- Checking only the previous version when older consumers remain

## Interview Questions

**1. Backward or forward?**

Backward means a new reader reads old data. Forward means an old reader reads new data.

**2. Why use a registry?**

To store versions and enforce agreed compatibility.

**3. Does a valid schema mean good data?**

No. Semantic and quality checks are also needed.

## Links

- Schema Evolution
- Schema Validation and Data Contracts
