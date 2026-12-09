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

## Deep Dive

**A contract that is checked before damage**

Without schemas a producer can rename a field on Friday, and ten consumers fail at the weekend, or worse, read null. A registry checks a new schema against the old ones when it is registered, so the incompatible change fails at the producer, in CI if you do it well. The benefit is moving the error to the person who can fix it, at the moment they make it.

**How it works in a message**

The producer registers the schema and receives an ID. Each message contains the ID, usually at the beginning of the payload, or in a header in newer setups, and the data. The consumer reads the ID, fetches the schema once, caches it, and decodes. So messages are small and self-identifying. A plain Avro reader that does not know about the prefix fails with strange errors, which is a frequent practical problem.

**Subjects**

Compatibility is checked within a subject. The usual naming is by topic with -value or -key. Naming by record type allows several types in a topic, with order between them, and needs consumers that understand it. Choose one policy for the organization.

**Backward, forward, full**

Backward: new schema can read old data, so upgrade consumers first. Adding a field with a default is backward compatible. Removing a field is too. Forward: old schema can read new data, so producers first. Adding a field is forward compatible. Full: both, so only fields with defaults can be added or removed. Transitive means compared with all earlier versions, not only the last: without it, version 3 may be compatible with 2 and not with 1, while topics with long retention still contain 1.

| Change in Avro | Backward | Forward |
|---|---|---|
| Add field with default | Yes | Yes |
| Add field without default | No | Yes |
| Remove field with default | Yes | Yes |
| Remove field without default | Yes | No |
| Rename without alias | No | No |
| int to long | Yes | No |

Reproduce this by reasoning: who reads what, and can the missing field be filled?

**Protobuf and JSON Schema**

Protobuf uses field numbers, so names can change, and numbers must never be reused: reserve removed ones. Missing scalar fields read as defaults, so zero and absent may be confused unless presence is tracked. JSON Schema has open and closed content models, which determine whether adding a field is compatible. Its rules are the most surprising of the three.

**Compatible is not correct**

Changing the meaning of amount from euros to cents passes every check. A registry knows structure, not semantics. Add documentation, units in names, quality rules and versions for changes of meaning: a new field amount_cents is safer.

**Breaking changes, when you must**

Create a new topic with version 2, let the producer write both for a time, migrate consumers, stop the old. Or a translator between. It costs, so it is planned and announced.

**Governance**

Who may register? Disable automatic registration in production, register through CI with review. Otherwise any application starts a new version by accident. Back up the registry: without it, nobody can decode. It is critical infrastructure.

**Failure behavior**

Clients cache IDs, so a short outage affects only new schemas. A new consumer cannot start. Plan for it.

**Data contracts**

A contract adds to schema: owner, meaning, quality rules, freshness, personal data flags and change process. The registry is its technical part.

**Check compatibility like a registry**

```python
def can_read(reader, writer):
    return all(f in writer or "default" in spec for f, spec in reader.items())

v1 = {"id": {}, "city": {}}
added_default = {**v1, "tier": {"default": "none"}}
added_required = {**v1, "tier": {}}
removed = {"id": {}}
renamed = {"id": {}, "town": {}}
for name, new in [("add default", added_default), ("add required", added_required), ("remove", removed), ("rename", renamed)]:
    print(name, "backward", can_read(new, v1), "forward", can_read(v1, new))
```

**Output:** add default True True, add required False True, remove True False, rename False False

**Why transitive matters**

```python
def can_read(reader, writer):
    return all(f in writer or "default" in spec for f, spec in reader.items())

v1 = {"id": {}}
v2 = {"id": {}, "x": {"default": 0}}
v3 = {"id": {}, "x": {}}
print(can_read(v2, v1), can_read(v3, v2), can_read(v3, v1))
```

**Output:** True True False. Each step was compatible, but version 3 cannot read version 1.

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

## Interview Answers in Depth

**What problem does a schema registry solve?**

**Strong answer:** It stores versions, checks compatibility before producers publish and lets consumers decode by ID. Teams can change independently. It does not validate meaning, so I add contracts and quality checks.

**Backward or forward: which do you choose?**

**Strong answer:** It depends on who upgrades first and on replay. If consumers upgrade first or must reread old data, backward. If producers are first, forward. For shared, long-retained topics I use full transitive.

**Follow-up: how do you rename a field?** Add the new one, write both, migrate consumers, remove the old one later, or use aliases where supported.

**Trap:** swapping the definitions.

**A producer changed euros to cents and everything broke, although the registry accepted it. What do you do?**

**Strong answer:** Stop the spread, identify affected offsets, correct through replay, and tell consumers. Then prevent: semantic versioning of meaning, units in names, tests on distribution, and contract review.

## Links

- Schema Evolution
- Schema Validation and Data Contracts
