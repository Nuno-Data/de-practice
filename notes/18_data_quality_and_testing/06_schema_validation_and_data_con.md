# Schema Validation and Data Contracts

## Summary

Schema validation rejects data with **wrong columns or types**. A data contract is an agreed, versioned interface: **schema, meaning, quality rules, freshness and ownership** between producer and consumer.

## Key Concepts

| Part of a contract | Example |
|---|---|
| Schema | order_id integer, required |
| Semantics | amount in euros including VAT |
| Quality | order_id unique, amount >= 0 |
| Service level | Available by 06:00, 99 percent |
| Owner and contact | Orders team |
| Versioning | Breaking change needs a new major version |

- Additive changes are usually safe. Removing or renaming fields breaks consumers
- Enforce at the boundary, in CI and at runtime
- Open Data Contract Standard (ODCS) is a common YAML format

## Deep Dive

**The problem contracts solve**

In most companies the data team consumes tables that application teams own. The application team renames a column to improve their code, deploys on Friday, and every pipeline breaks on Saturday. Nobody did anything wrong in their own view. A contract makes the dependency explicit: the producer promises an interface, and changes to it follow a process, just as with a public API.

**What a contract contains**

Schema with types and required fields. Meaning of each field in words, including units and time zones. Quality rules and thresholds. Service level: when data arrives, how fresh, how available. Owner and support channel. Version and change policy. Sometimes privacy classification and allowed uses. The Open Data Contract Standard defines a YAML structure for this, and tools such as Data Contract CLI can test data against it.

**Enforcement points**

Producer CI: a test fails if the producer's change breaks the contract, before deployment. This is the most effective point, because the person changing the code sees the failure. Ingestion: validate incoming data and route failures to a quarantine with reasons. Consumer: tests and monitoring confirm the promise holds. Schema registries for events enforce compatibility at publish time.

**Compatibility rules**

Backward compatible: new consumers can read old data, for example adding an optional field. Forward compatible: old consumers can read new data, for example ignoring unknown fields. Breaking changes: remove a field, rename, change type, change meaning, make optional field required, narrow allowed values. Breaking changes need a new version, a migration period where both are published, and communication. Changes of meaning are the most dangerous because no schema check sees them: amount suddenly including tax.

**Validation at ingestion**

Strict mode rejects unknown fields and wrong types. Lenient mode coerces and records warnings. Choose per source. Never let coercion hide problems silently: "7" to 7 is fine, "N/A" to null should be counted. Bad records go to a dead letter or quarantine table with the error, so you can fix and replay. Failing the whole batch for one bad record is usually wrong. Accepting a batch where 30 percent fail is also wrong: set a threshold.

**Schema on read versus schema on write**

Lakes made schema on read popular: store anything, interpret later. It moves the cost of errors to every reader. Warehouses and table formats with enforced schemas catch errors at write. Modern practice: land raw data as is, then enforce a schema when creating the first typed layer, with a contract describing that layer.

**Schema evolution in table formats**

Delta and Iceberg allow adding columns, and Iceberg tracks columns by ID so renames are safe for readers. Automatic schema evolution (mergeSchema) is convenient but lets producers change your table without review. Enable it consciously and alert on schema changes.

**Contracts are an organizational tool**

Technology is the easy part. The hard part is that producers must agree to take responsibility. Start with one critical source, show the value with an incident that the contract would have prevented, and make contract tests part of the producer's pipeline with minimal effort for them. A contract nobody signed is a wish.

**Quarantine instead of failing everything**

```python
rows = [{"id": 1, "amount": "10.5"}, {"id": 2, "amount": "N/A"}, {"id": 3, "amount": "7"}]
good, quarantine = [], []
for r in rows:
    try:
        good.append({**r, "amount": float(r["amount"])})
    except ValueError as e:
        quarantine.append({**r, "error": str(e)[:30]})
failure_rate = len(quarantine) / len(rows)
print(len(good), quarantine[0]["id"], round(failure_rate, 2), "stop" if failure_rate > 0.1 else "continue")
```

**Output:** 2 2 0.33 stop. Bad rows are kept with their error, and a high failure rate stops the batch.

**Compatibility check of a new version**

```python
def compatible(old, new):
    problems = [f"removed {f}" for f in old if f not in new]
    problems += [f"type {f}" for f in old if f in new and old[f]["type"] != new[f]["type"]]
    problems += [f"now required {f}" for f in new if new[f].get("required") and not old.get(f, {}).get("required")]
    return problems or ["compatible"]

v1 = {"id": {"type": "int", "required": True}, "email": {"type": "str"}}
v2 = {"id": {"type": "int", "required": True}, "email": {"type": "str", "required": True}, "phone": {"type": "str"}}
print(compatible(v1, v2))
```

**Output:** ['now required email']. Adding optional phone is fine, making email required breaks old data.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Event schemas | Glue Schema Registry | Pub/Sub schemas |
| Table schema | Glue Data Catalog | BigQuery table schema |

## Examples

**Python: validate records with Pydantic**

```python
from pydantic import BaseModel, Field, ValidationError

class Order(BaseModel):
    order_id: int
    amount: float = Field(ge=0)
    currency: str = Field(pattern="^[A-Z]{3}$")

good, bad = [], []
for raw in [{"order_id": "7", "amount": 10, "currency": "EUR"}, {"order_id": 8, "amount": -1, "currency": "eur"}]:
    try:
        good.append(Order(**raw))
    except ValidationError as e:
        bad.append(len(e.errors()))
print(len(good), bad)
```

**Output:** 1 [2]. The string "7" was converted, the second record has two errors.

**Python: is a schema change breaking**

```python
old = {"order_id": "int", "amount": "float", "note": "str"}
new = {"order_id": "int", "amount": "str", "channel": "str"}
removed = sorted(old.keys() - new.keys())
changed = sorted(k for k in old.keys() & new.keys() if old[k] != new[k])
added = sorted(new.keys() - old.keys())
print(removed, changed, added, "breaking" if removed or changed else "safe")
```

**Output:** ['note'] ['amount'] ['channel'] breaking

**Contract excerpt (simplified)**

```text
dataset: orders
owner: orders-team
version: 2.1.0
columns:
  - name: order_id
    type: integer
    required: true
    unique: true
  - name: amount
    type: decimal
    rules: [">= 0"]
freshness: "06:00 daily"
```

## Common Pitfalls

- A contract only in a wiki, not enforced
- Silent type coercion that hides problems
- Breaking changes without versioning
- Contracts without an owner

## Interview Questions

**1. What is a data contract?**

An agreed, versioned interface with schema, meaning, rules, service level and owner.

**2. Which changes are breaking?**

Removing, renaming or changing the type or meaning of a field, and tighter rules.

**3. Where do you enforce it?**

In the producer's CI, at the ingestion boundary, and with monitoring after.

## Interview Answers in Depth

**An upstream team keeps breaking your pipelines. What do you do?**

**Strong answer:** Propose a data contract for the tables we use: schema, meaning, rules and freshness, owned by them, with a test in their CI that fails before a breaking deploy. Meanwhile I validate at ingestion with a quarantine and alerts so breaks are caught early and loudly.

**Follow-up: what if they refuse?** I show the cost of past incidents, start with the one most critical table, and make the test easy for them to adopt. Escalate through data ownership if needed.

**What is a breaking change?**

**Strong answer:** Anything that makes existing consumers fail or misread: removing, renaming, changing type, making a field required, narrowing values, or changing meaning such as units.

**Trap:** thinking that only schema changes are breaking.

**Reject the batch or the record?**

**Strong answer:** Quarantine bad records with reasons and continue, unless the failure rate passes a threshold that signals a systemic problem. Then stop and alert.

## Links

- Source Systems and Data Contracts
- Schema Evolution
