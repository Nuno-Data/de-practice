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

## Deep Dive

**You do not control the source, so you must understand it**

A source system exists to serve its users, not your warehouse. Its team will rename a column, reuse a status, reload old data or change when a timestamp is set, and from their point of view nothing broke. Your pipeline then produces wrong numbers without an error. Understanding and agreement are the only real protection, and tests are the alarm.

**What to ask before writing code**

- What does one row represent, and what identifies it for ever?
- Are rows updated or deleted? Physically or with a flag?
- Is there a reliable change indicator? Who sets it, and is it set by bulk scripts?
- Can old records change, and how old?
- What load can the system bear, and when?
- Which time zone are the times in?
- Which fields are personal or confidential?
- Who do we call, and how are changes announced?

The question about bulk scripts is famous for a reason: an updated_at column maintained by the application is usually not touched by a manual SQL fix, so your incremental load misses exactly the corrections.

**Profile before you believe**

Documentation describes intentions. Count rows, nulls, distinct values, minimum and maximum, duplicates on the supposed key, orphans, and the distribution of dates. Look at the strange values: 9999-12-31, -1, N/A, test. Each is a convention that somebody knows. Profiling for two hours often saves two weeks.

**What a data contract is**

A contract makes expectations explicit and enforceable: schema, meaning, keys, allowed values, freshness, volume, compatibility rules, privacy and ownership. The important word is enforceable. A document that nobody checks is a wish. A contract is checked by the producer's CI before a release, and at the boundary when data arrives.

**Producer-side or consumer-side?**

Checking when data arrives protects you, but the damage has already left the source. Checking in the producer's build prevents it, but needs their cooperation. Start with consumer-side checks and evidence: three incidents with a cost are a better argument for a contract than a presentation about data mesh. Offer something in return, such as telling them which columns are used, so that they can safely remove the others.

**Coupling to internal tables**

Reading an application's internal tables directly means you depend on its private design. Every refactor can break you. Better interfaces are events, a published view, an API or a replicated and documented dataset. The view is often the cheapest: the team can change tables behind it as long as the view stays the same.

**Compatibility, precisely**

Adding an optional field is usually safe. Removing, renaming or changing type is not. Changing meaning is the worst, because no schema check can see it: amounts switch from gross to net, or a status gains a new value. For meaning you need versioned definitions, distribution checks and people who talk to each other.

**When the contract is violated**

Decide in advance, by severity. Unknown extra field: accept and report. Wrong type in a few rows: quarantine and continue below a threshold. Missing key or huge volume drop: stop publication and keep the last good data. Making the decision during an incident leads to inconsistent choices.

**Consistent reads**

Extracting a large table in pieces while it changes gives an inconsistent copy: a row may move between pieces and be read twice or not at all. Use a snapshot transaction, a replica at a fixed point, or CDC with a coordinated snapshot. And do not let a six-hour read transaction stop cleanup on the primary.

**Contract check with severity**

```python
def evaluate(rows, expected_min):
    result = {"stop": [], "quarantine": 0, "accept": 0}
    if len(rows) < expected_min:
        result["stop"].append("volume")
    for row in rows:
        if row.get("id") is None:
            result["stop"].append("missing key")
        elif not isinstance(row.get("total"), (int, float)):
            result["quarantine"] += 1
        else:
            result["accept"] += 1
    return result

print(evaluate([{"id": 1, "total": 20}, {"id": 2, "total": "x"}], 2))
print(evaluate([{"id": None, "total": 1}], 100))
```

**Output:** one accepted and one quarantined, then a stop for volume and missing key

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

## Interview Answers in Depth

**A source team renamed a column and our pipeline broke. How do you prevent it?**

**Strong answer:** Immediately I restore with a mapping and check whether earlier changes went unnoticed. Then I reduce coupling by moving to a published view or event schema, add schema and distribution checks at the boundary, and agree a contract that the producer's CI verifies, with a deprecation period. I also share usage, so they know what is safe to change.

**Follow-up: the team refuses.** I protect our side with strict boundary checks, quantify the cost of incidents, and escalate to whoever owns both outcomes.

**Trap:** only adding a try and except.

**How do you know a source's updated_at can be trusted?**

**Strong answer:** I test it. I compare snapshots from two days and look for rows whose content changed while updated_at did not. I ask about bulk scripts, triggers and clock settings. If it is unreliable, I use CDC from the log, snapshot comparison or a wide overlap with reconciliation.

**What is in a data contract?**

**Strong answer:** Schema and types, meaning and grain, keys, quality rules, freshness and volume, compatibility and versioning, privacy classification, owner and support, and what happens on violation. It must be enforced automatically, or it is only documentation.

## Links

- Schema Validation and Data Contracts
- Schema Evolution
