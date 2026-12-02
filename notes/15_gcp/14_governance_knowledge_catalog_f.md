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

## Links

- Data Catalogs and Metadata
- Data Lineage
