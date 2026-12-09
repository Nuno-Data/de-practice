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

## Deep Dive

**Schemas change because businesses change**

The goal is not to prevent change. It is to make change safe, visible and boring. A schema that never changes is either perfect or abandoned.

**Who must understand whom?**

Compatibility has a direction. Backward compatible means that a new reader understands old data: needed when you keep history or upgrade consumers first. Forward compatible means that an old reader understands new data: needed when producers upgrade first and consumers later. Full means both. In a pipeline with stored history and many consumers, you usually need both, at least for a period.

So the order of deployment follows from the compatibility. Backward: upgrade consumers before producers. Forward: upgrade producers first. Remembering this rule is more useful than remembering the definitions.

**Change by change**

| Change | Safe when |
|---|---|
| Add optional field with default | Readers ignore or default it |
| Add required field | Old data can be given a value |
| Remove field | Nobody uses it, or readers have a default |
| Widen type, int to long | All readers support it |
| Narrow type | Almost never |
| Rename | Only with aliases or a two-step change |
| Change unit or meaning | Never in place |

**Meaning changes are invisible**

If amount changes from euros to cents, every schema check passes and every total is 100 times larger. Put the unit in the name, as in amount_cents. Treat a change of meaning as a new field. Distribution checks, such as the median today against last week, are the only automatic alarm.

**Expand and contract**

Add the new field beside the old one. Write both. Backfill. Move readers one by one. Verify that nobody reads the old one, using query logs rather than hope. Stop writing it, then remove it. It takes weeks and avoids a risky night. The step people skip is verification, and the step people forget is the removal, so systems fill with dead columns.

**Enforcement against flexibility**

Strict rejection protects consumers, but stops loading when someone adds a harmless field. Accepting everything keeps data flowing, but lets errors spread. A layered policy is better: raw accepts and preserves everything, staging enforces known columns and types, and marts are strict contracts. New fields are captured in raw, reported, and added on purpose.

**Formats help differently**

CSV has no schema, and position matters, so inserting a column in the middle shifts everything. JSON has names but no types. Avro resolves writer and reader schemas, with defaults and aliases. Protobuf identifies fields by number, so renaming is easy, but numbers must never be reused. Parquet stores a schema per file, and different files may disagree. Iceberg tracks columns by ID, so rename and reorder are safe. Delta enforces a schema and allows controlled evolution.

**Type inference, the silent evolver**

If a tool infers types from data, an identifier column is an integer until the day a letter appears, or until a column is all null in one file and becomes a string. Declare types at the boundary.

**Nested data**

Evolution inside structures and arrays is where many tools are weakest. Test adding a field inside an array of structures in your exact engine before relying on it.

**Detect, decide, act**

Compare the incoming schema with the expected one on every run. Classify differences as additive, compatible or breaking. Additive: continue and notify. Compatible: continue under a rule. Breaking: stop publication or quarantine, and call the owner. Record the history of schemas with dates, because later you will need to know when a column appeared.

**Replaying old data**

If a job may reprocess events from two years ago, it must read all versions since then. Keep upgrade functions, version 1 to 2 and 2 to 3, so that the core logic handles only the newest form.

**Upgrade old events step by step**

```python
def v1_to_v2(e):
    return {"version": 2, "id": e["id"], "amount_cents": round(e["amount"] * 100)}

def v2_to_v3(e):
    return {**e, "version": 3, "currency": e.get("currency", "EUR")}

def upgrade(e):
    steps = {1: v1_to_v2, 2: v2_to_v3}
    while e["version"] in steps:
        e = steps[e["version"]](e)
    return e

print(upgrade({"version": 1, "id": 7, "amount": 12.5}))
print(upgrade({"version": 3, "id": 8, "amount_cents": 900, "currency": "USD"}))
```

**Output:** both events end in version 3, with 1250 cents in EUR and 900 cents in USD.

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

## Interview Answers in Depth

**What is backward and forward compatibility?**

**Strong answer:** Backward: new code reads old data. Forward: old code reads new data. For a topic with history and independent teams, I aim for both. It also determines deployment order: for backward, consumers first, and for forward, producers first.

**Trap:** mixing up the directions. Define who is new and who is old.

**How do you rename a column used by 30 dashboards?**

**Strong answer:** Expand and contract: add the new name, keep the old one through a view or both columns, find usage from query logs and lineage, migrate readers, announce a date, verify zero use, then remove. I never rename in place.

**A new column appeared in the source overnight. What should the pipeline do?**

**Strong answer:** Keep it in raw, continue if it is additive and not sensitive, notify the owner, and add it deliberately to the model. If it might contain personal data, I restrict access until it is classified.

## Links

- Schema Registry
- DDL and DML
