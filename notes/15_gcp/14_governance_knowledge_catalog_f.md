# Governance: Knowledge Catalog (formerly Dataplex)

## Summary

Knowledge Catalog supports discovery, metadata, lineage and data governance. Data Catalog, its older service, was documented for **discontinuation from June 1, 2026**.

## Key Concepts

| Feature | Purpose |
|---|---|
| Entry | Describes an asset |
| Aspect | Structured metadata |
| Glossary | Business terms |
| Lineage | Data relationships |
| Data quality | Checks and results |
| Data product | Curated shared data |

- APIs, clients and IAM names can still use Dataplex
- Catalog metadata does not replace access control or data tests

## Deep Dive

**Governance in one question**

Can a person find the right data, understand it, trust it, and obtain access legally, within a day? Tools support each verb: search and metadata (find), glossary and descriptions (understand), quality and lineage (trust), policies and requests (access). Answer from this and not from product names.

**Metadata model**

Entries describe assets. Aspects are structured metadata with types: owner, classification, retention, quality score. BigQuery and others register technical metadata automatically, business metadata is yours. Make required aspects few: owner, purpose, classification, freshness. Ten mandatory fields are filled with "n/a".

**Lineage**

BigQuery jobs, Dataflow, managed Airflow and Spark report lineage at table level, with column-level for supported jobs. Custom systems can send OpenLineage events. Use it for impact (what breaks), root cause (where did it come from) and privacy (where did the email column go). Gaps: exports to spreadsheets, scripts with service accounts, copies outside. State the gaps.

**Quality scans**

Rules such as non-null, range, uniqueness, row conditions, aggregate, with sampling and incremental scans, results to BigQuery and alerts. Auto-suggested rules from profiling are a beginning: they learn that your wrong data is normal. A human must confirm.

**Classification and protection**

Sensitive Data Protection inspects and finds emails, cards, IDs, with likelihood. False positives and negatives exist. Sampling a 10 TB table reduces cost. Result to policy tags: column-level security and dynamic masking in BigQuery. The complete chain (discover, tag, enforce, audit) is the answer to "how do you protect personal data?".

**Access that scales**

Groups by role and domain, tags by sensitivity, policies by tag. 50 tables with individual grants becomes 5 tags. Row policies by region. Request flow with owner approval and expiry.

**Ownership**

Domain teams own data, a platform team owns the tools, and a small group owns rules. A central team approving each column becomes a queue. No central rules makes 12 dialects. Federated governance is the middle.

**Privacy duties**

Purpose, retention, deletion on request, location. Deletion needs lineage: source, bronze, silver, marts, exports, ML features, backups. Practise with a fictional person. Pseudonymization with a key lets you forget by deleting the key (crypto-shredding), as long as keys are per person.

**Measuring governance**

Percentage of production tables with owner, quality rule and classification. Time from request to access. Incidents found by rules before users. Not the number of catalog entries.

**Small start**

Ten critical tables: owner, description, quality rules, classification, lineage. Show value, then extend. Programs that begin with cataloging everything usually stop.

**Names**

Dataplex became Knowledge Catalog, and the older Data Catalog is discontinued. APIs may still use earlier names. If the interviewer uses an old name, acknowledge both.

**Masking by role**

```sql
CREATE OR REPLACE TABLE people AS SELECT * FROM (VALUES (1, 'ana@example.com', 'PT'), (2, 'rui@example.com', 'PT')) AS t(id, email, country);
SELECT id, CASE WHEN role = 'privacy' THEN email ELSE 'xxx@' || split_part(email, '@', 2) END AS email
FROM people CROSS JOIN (VALUES ('analyst')) AS r(role) ORDER BY id;
```

**Result:** both rows show xxx@example.com for an analyst

**Forgetting by deleting a key**

```python
import hashlib, hmac

keys = {"person-1": b"k1", "person-2": b"k2"}

def token(person):
    return hmac.new(keys[person], person.encode(), hashlib.sha256).hexdigest()[:8]

stored = token("person-1")
del keys["person-1"]
print("person-1" in keys, len(stored), token("person-2") != stored)
```

**Output:** False 8 True. The stored token can no longer be recomputed from the person without the key. Real encryption and legal advice are needed in practice.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Catalog | Glue Data Catalog, SageMaker Catalog | Knowledge Catalog |
| Data permissions | Lake Formation | IAM and data policies |
| Sensitive discovery | Macie | Sensitive Data Protection |

## Examples

**Python: check metadata completeness**

```python
required = {"owner", "description", "classification", "freshness"}
entry = {"owner": "sales", "description": "Orders", "classification": "internal"}
print(sorted(required - entry.keys()))
```

**Output:** ['freshness']

**Python: downstream impact**

```python
edges = {"raw": ["staging"], "staging": ["orders"], "orders": ["dashboard", "finance"]}
queue, impact = ["raw"], []
while queue:
    for child in edges.get(queue.pop(0), []):
        impact.append(child)
        queue.append(child)
print(impact)
```

**Output:** ['staging', 'orders', 'dashboard', 'finance']

**SQL: quality checks**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 50), (2, NULL), (2, 20)) AS t(id, total);
SELECT COUNT(*) - COUNT(DISTINCT id) AS duplicate_ids, SUM(CASE WHEN total IS NULL THEN 1 ELSE 0 END) AS missing_totals FROM orders;
```

**Result:** 1 duplicate ID and 1 missing total

**Python: classify with rules (demonstration)**

```python
columns = ["order_id", "email", "birth_date", "total"]
sensitive = {"email", "birth_date", "phone"}
print([column for column in columns if column in sensitive])
```

**Output:** ['email', 'birth_date']. Name rules alone are not enough.

## Common Pitfalls

- Building new work on Data Catalog
- Treating a description as access control
- Publishing a data product without quality and ownership

## Interview Questions

**1. Catalog or IAM?**

A catalog describes assets. IAM controls access.

**2. Why use lineage?**

To understand origin, impact and incidents.

**3. What is a data product?**

Curated data with meaning, ownership, quality and access expectations.

## Interview Answers in Depth

**How would you introduce data governance?**

**Strong answer:** Start with the decisions and data that matter most. Assign owners, define the minimum metadata, classify, set access by group and tag, add quality rules and lineage, and measure. Extend by domain. Automate the technical part, keep meaning with people.

**Trap:** buying a catalog and calling it governance.

**How do you find and protect personal data in BigQuery?**

**Strong answer:** Scan samples, review findings, apply policy tags with masking, restrict with groups, audit access, limit exports with perimeters, retention and deletion process. Repeat for new tables automatically.

**Follow-up: how do you handle a deletion request?** Lineage to all copies, deletes, rewriting where needed, backups by expiry, evidence.

**What are the limits of lineage?**

**Strong answer:** It covers integrated systems, misses manual copies, dynamic code and external tools, and shows flow, not correctness.

## Links

- Data Catalogs and Metadata
- Data Lineage
