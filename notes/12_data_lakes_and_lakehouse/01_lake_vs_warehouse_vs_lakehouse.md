# Lake vs Warehouse vs Lakehouse

## Summary

A **data lake** stores many kinds of files, a **warehouse** manages analytical tables, and a **lakehouse** adds table management and governance to lake storage.

## Key Concepts

| Aspect | Lake | Warehouse | Lakehouse |
|---|---|---|---|
| Storage | Files and objects | Managed tables | Open table files |
| Schema | Often applied on read | Usually applied on write | Managed table schema |
| Transactions | Not from files alone | Yes | Through the table format |
| Engines | Many | Usually platform-led | Several compatible engines |
| Main risk | Data swamp | Cost or lock-in | Compatibility and maintenance |

- The categories overlap, and one company may use all three
- Open files do not guarantee that every engine supports every feature

## Deep Dive

**Start with the history, because it explains the design**

Warehouses came first: structured, fast, expensive, closed. Around 2010 companies had logs, JSON, images and machine learning, which did not fit or cost too much, so they put files into Hadoop and later object storage. That was the lake: cheap, open, any type. It lost what warehouses gave: transactions, schema, updates, security, good performance. Teams then copied lake data into a warehouse and had two systems, two security models and a delay. The lakehouse tries to put the missing guarantees on the open files.

**What exactly is missing from plain files**

Atomic change across several files. Update and delete of rows. Isolation between reader and writer. Schema enforcement. A history. Efficient listing. Statistics to skip files. Every one of these is a problem a table format solves with metadata. If you can name the list, you can explain why table formats exist without memorizing features.

**A swamp is an organization problem**

A lake becomes a swamp when nobody knows what a file means, who owns it, whether it is complete and whether it may be used. Technology cannot repair that. Minimum rules: every dataset has an owner, a description, a schema, a freshness expectation, a classification and a retention period. No registration, no production path. Delete what has no owner after a warning.

**Schema on read and on write**

Schema on read delays the decision: any file is accepted and errors appear when somebody queries, perhaps months later and for every reader. Schema on write rejects at the border, once. The good combination is raw files with loose schema, and a strict schema from the first cleaned table on.

**Open, with a precise meaning**

Open file format (Parquet), open table format (Delta, Iceberg, Hudi), open catalog protocol, open engine. A platform can be open at one level and closed at another. If the files are Iceberg but only one vendor's catalog can commit, you can read elsewhere, and writing is tied. Ask at which level the lock exists.

**Cost example**

100 TB at about 23 per TB and month is 2,300 per month in a standard object class. If a warehouse also stores a copy, add a similar sum, plus the pipeline and the delay. Storage is rarely the largest bill. The larger costs are the second pipeline, reconciliation and people. So argue for one copy with operational reasons and not with storage price.

**Where a warehouse still wins**

Hundreds of concurrent dashboard users at sub-second latency, fine-grained security without assembly, transactions over several tables, and small teams who want nothing to operate. Where a lakehouse wins: large volumes, machine learning directly on tables, several engines, streaming and batch in one table, data that must remain in your own storage.

**Both, usually**

Many companies keep bronze and silver in Iceberg or Delta and serve gold from a warehouse, native or through external reading of the same tables. This is not failure of the idea. Say which data is authoritative, and never maintain the same table in two places by hand.

**Performance comes from layout**

A lakehouse table of 400 well-sized, sorted files with statistics may be as quick as a warehouse. The same data in 400,000 files is unusable. Warehouses do the maintenance for you. In a lakehouse somebody must own it, or pay a managed service for it.

**Monthly cost with and without a copy**

```python
tb, price = 100, 23
one_copy = tb * price
two_copies = one_copy + tb * price + 1500  # pipeline and checks, illustrative
print(one_copy, two_copies, two_copies - one_copy)
```

**Output:** 2300 6100 3800

**Schema on read fails late**

```python
raw = ['{"id": 1, "total": 10}', '{"id": 2, "total": "ten"}']
import json
accepted = [json.loads(x) for x in raw]
print(len(accepted))
try:
    print(sum(r["total"] for r in accepted))
except TypeError as e:
    print("error for the reader:", type(e).__name__)
```

**Output:** 2 rows are accepted, and the error appears only for the reader: TypeError.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Lake | S3 | Cloud Storage |
| Warehouse | Redshift | BigQuery |
| Lakehouse | S3, Iceberg, Glue, Athena | Cloud Storage, Lakehouse (formerly BigLake), BigQuery |

## Examples

**SQL: query files without loading a table**

```python
import duckdb, tempfile
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "orders.parquet"
    pq.write_table(pa.table({"city": ["Porto", "Porto", "Lisbon"], "total": [50, 30, 20]}), path)
    with duckdb.connect() as db:
        print(db.execute("SELECT city, SUM(total) FROM read_parquet(?) GROUP BY city ORDER BY city", [str(path)]).fetchall())
```

**Output:** [('Lisbon', 20), ('Porto', 80)]

**Python: files alone can show a partial write**

```python
published = ["part-1", "part-2"]
new_files = ["part-1", "part-2", "part-3"]
print(len(published), len(published + new_files[2:]))
```

**Output:** 2 3. Without a table commit, readers may see a set that is still changing.

**Python: choose from needs**

```python
def choose(open_engines, managed_bi, unstructured):
    if unstructured and not managed_bi:
        return "lake"
    if open_engines:
        return "lakehouse"
    return "warehouse"

print(choose(False, True, False), choose(True, True, False), choose(False, False, True))
```

**Output:** warehouse lakehouse lake. Use this as a discussion aid, not a universal rule.

## Common Pitfalls

- Calling an unmanaged folder a lakehouse
- Copying the same data into every platform
- Assuming open formats remove all lock-in
- Ignoring catalogs and governance

## Interview Questions

**1. Lake or lakehouse?**

A lake stores files. A lakehouse adds reliable table management and governance.

**2. Is a warehouse obsolete?**

No. It remains a strong choice for managed analytics.

**3. What makes a lakehouse reliable?**

Table commits, schemas, catalogs, quality, access control and maintenance.

## Interview Answers in Depth

**Compare lake, warehouse and lakehouse.**

**Strong answer:** A lake is cheap open storage for any file, without table guarantees. A warehouse is managed tables with strong SQL, security and concurrency. A lakehouse keeps open files and adds transactions, schema, history and statistics through a table format and catalog. I choose by engines, users, governance, maintenance capacity and where data must live. Many architectures combine them.

**Follow-up: what is the biggest operational difference?** In a lakehouse, compaction, cleanup and catalog are your responsibility unless a service does them.

**Trap:** "a lakehouse is a lake with SQL".

**How do you prevent a data swamp?**

**Strong answer:** Ownership, registration, contracts, quality gates, classification, retention and usage review. A dataset without an owner is archived and then removed. Technology only enforces these decisions.

**Management wants to replace the warehouse by a lakehouse. How do you respond?**

**Strong answer:** I ask which problem: cost, lock-in, machine learning, delay. I measure concurrency and latency needs, test the heaviest dashboards on the new platform, estimate maintenance, and migrate one subject. If the only reason is fashion, I say so with numbers.

## Links

- What a Data Warehouse Is
- Open Table Formats Overview
