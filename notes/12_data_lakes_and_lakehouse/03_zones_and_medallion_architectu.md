# Zones and Medallion Architecture

## Summary

Zones organize data by **quality and purpose**. Medallion names are commonly bronze, silver and gold, but clear contracts matter more than labels.

## Key Concepts

| Zone | Purpose | Example |
|---|---|---|
| Bronze | Preserve source data and metadata | Raw orders |
| Silver | Clean, deduplicate and integrate | Valid orders |
| Gold | Business-ready | Daily revenue |
| Quarantine | Failed records | Missing key |

- Raw data still needs access controls
- A dataset should move forward only after its checks pass

## Deep Dive

**Labels hide decisions**

Bronze, silver and gold are useful words only if your team can answer: what is guaranteed here, who may read, how long is it kept, how is it rebuilt? A team with three folders and no guarantees has a naming convention. Begin your interview answer with guarantees.

**Bronze: evidence**

Append what arrived, unchanged, with source, arrival time, file or offset, and batch ID. Do not deduplicate, do not filter. Accept strange types as text or variant. Bronze lets you answer "what did we receive?" and rebuild. Its weak point is personal data, so encrypt, restrict and expire it. Deletion requests must reach it, which is why bronze is often a table and not only files.

**Silver: one truth per entity**

Types, units, time zone, unique keys, latest version or history, matched across sources, validated. One row means one clear thing. Rules here are technical and general, not special for a report. A silver table should be usable by several gold tables. If it serves only one, perhaps you do not need it.

**Gold: an answer**

Grain, metrics and names of the business, small enough to be quick, tested against trusted totals. Gold may be a star, a wide table or an aggregate. It can be deleted and rebuilt at any time, which is a good test of whether logic is in the right place.

**Quarantine is part of the design**

A failed record is stored with reason, rule, time and source position, not thrown away. Then: received = accepted + quarantined + duplicates. Somebody owns it, with a limit that stops the pipeline, and a way to replay after the fix. Quarantine without replay is a bin.

**Moving between zones**

Process incrementally: what is new in bronze since my last committed position? With Delta or Iceberg, the table version or snapshot is this position. Save the position with the result. When logic changes, rebuild silver from bronze into a new table, compare, switch. Plan the cost: rebuilding two years may take a day, so partition the rebuild.

**Late and changing records**

An order corrected after three days changes silver by merge, and the gold for that day must be recomputed. Find affected days from the changes, and replace those days. If gold is always rebuilt for the last N days, define N from measured lateness.

**Number of copies**

Three layers can mean 3 times storage plus history. For 10 TB daily raw, bronze of 90 days is 900 TB. Keep bronze short when the source can replay, use compression, and expire snapshots. A layer that only renames columns can be a view.

**Streaming and batch in one layout**

Bronze may receive a stream, silver may run every minute, gold each hour. The promise is equal while the speed differs per layer. Do not make gold streaming because bronze is.

**Alternatives**

Landing, raw, curated, serving. Or data products with input and output ports. Names differ. If the interviewer uses other names, translate and continue.

**Reconcile every row**

```python
received = [(1, 10), (1, 10), (2, None), (3, 7), (None, 5)]
seen, accepted, quarantine, duplicates = set(), [], [], 0
for key, amount in received:
    if key is None or amount is None:
        quarantine.append((key, amount))
    elif key in seen:
        duplicates += 1
    else:
        seen.add(key)
        accepted.append((key, amount))
print(len(accepted), len(quarantine), duplicates, len(received) == len(accepted) + len(quarantine) + duplicates)
```

**Output:** 2 2 1 True

**Which gold days must be rebuilt?**

```sql
CREATE OR REPLACE TABLE changes AS SELECT * FROM (VALUES
    (7, DATE '2026-01-02', DATE '2026-01-05'), (8, DATE '2026-01-05', DATE '2026-01-05'), (9, DATE '2026-01-02', DATE '2026-01-05')
) AS t(order_id, order_day, arrived);
SELECT DISTINCT order_day FROM changes WHERE arrived = DATE '2026-01-05' ORDER BY order_day;
```

**Result:** 2026-01-02 and 2026-01-05

## AWS and GCP

| Layer | AWS | GCP |
|---|---|---|
| Bronze | S3 or Iceberg | Cloud Storage or Iceberg |
| Silver | Glue, EMR, Athena | Managed Service for Apache Spark, BigQuery |
| Gold | Redshift, Athena | BigQuery |
| Governance | Lake Formation, Glue | Knowledge Catalog, IAM |

## Examples

**Python: bronze, silver and gold with Delta**

```python
import tempfile
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    raw = [{"id": 1, "city": " Porto ", "total": "50"}, {"id": 1, "city": "Porto", "total": "50"}, {"id": 2, "city": "Lisbon", "total": "bad"}]
    write_deltalake(str(root / "bronze"), pa.Table.from_pylist(raw))
    good, quarantine = {}, []
    for row in DeltaTable(str(root / "bronze")).to_pyarrow_table(engine="datafusion").to_pylist():
        try:
            good[row["id"]] = {"id": row["id"], "city": row["city"].strip(), "total": float(row["total"])}
        except ValueError:
            quarantine.append(row)
    write_deltalake(str(root / "silver"), pa.Table.from_pylist(list(good.values())))
    silver = DeltaTable(str(root / "silver")).to_pyarrow_table(engine="datafusion")
    gold = {"orders": silver.num_rows, "revenue": sum(silver["total"].to_pylist())}
    print(gold, len(quarantine))
```

**Output:** {'orders': 1, 'revenue': 50.0} 1

**SQL: reconcile movement**

```sql
CREATE TABLE layer_counts AS SELECT * FROM (VALUES ('bronze', 3), ('silver', 1), ('quarantine', 1), ('duplicate', 1)) AS t(layer, row_count);
SELECT (SELECT row_count FROM layer_counts WHERE layer = 'bronze')
    = (SELECT SUM(row_count) FROM layer_counts WHERE layer <> 'bronze') AS balanced;
```

**Result:** true

**Python: gate publication**

```python
checks = {"unique_id": True, "valid_total": True, "fresh": False}
print("publish" if all(checks.values()) else "hold", [name for name, passed in checks.items() if not passed])
```

**Output:** hold ['fresh']

## Common Pitfalls

- Creating three copies with no useful difference
- Letting users query bronze by default
- Losing source identifiers
- Promoting data before checks

## Interview Questions

**1. What is medallion architecture?**

A layered approach that improves data from source form to business use.

**2. What belongs in bronze?**

Source data plus ingestion and lineage metadata.

**3. Does every pipeline need three layers?**

No. Use layers when they provide clear value.

## Interview Answers in Depth

**Explain the medallion architecture.**

**Strong answer:** Three levels of guarantee. Bronze preserves what arrived with metadata, silver is validated and integrated per entity, gold answers business questions. Each has a contract, access, retention and rebuild path. I reconcile counts between them and quarantine failures with a replay.

**Follow-up: do you always need three?** No. I add a layer when it protects from a risk or removes repetition.

**Trap:** describing it as just "clean, cleaner, cleanest".

**Where do you deduplicate?**

**Strong answer:** In silver, by business key and version, never in bronze, so evidence remains. Streaming may also deduplicate earlier within a limited window, as optimization.

**A silver rule was wrong for two months. What do you do?**

**Strong answer:** Fix and test the rule, rebuild the two months from bronze beside the current table, compare totals, publish, recompute the dependent gold and inform users what changed. If bronze was already expired, I check snapshots and the source, and review retention.

## Links

- Warehouse Architecture and Layers
- Data Quality Dimensions
