# Governance: Microsoft Purview

## Summary

Microsoft Purview offered a data map, catalog and lineage, and also security and compliance tools. **In November 2026 Microsoft announced that the data governance part retires** and that governance moves to Fabric.

## Key Concepts

| Part | State checked on 2026-12-03 |
|---|---|
| Unified Catalog | Being retired, maintenance mode until 12 November 2027 |
| Classic data governance (Azure Purview) | Being retired, same date |
| New data governance accounts | Cannot be created |
| Information Protection, DLP, compliance | Not affected, stays in Purview |
| Stated direction | Data governance consolidated in Microsoft Fabric |

**Concepts that remain in every tool**

- Scan: read metadata from sources. Classification: recognize sensitive data
- Glossary: business terms. Lineage: where data came from
- Data product: data with an owner, purpose and access process
- Sensitivity label: protection that follows the data

## Deep Dive

**What changed, precisely**

Microsoft's documentation, read on 3 December 2026, says that Unified Catalog and the classic data governance capabilities (formerly Azure Purview) are being retired, new data governance accounts cannot be created, and existing capabilities stay in maintenance mode through 12 November 2027. Microsoft is consolidating data governance in Fabric. Purview as a whole is not retired: data security and compliance continue. Secondary sources also report the Data Map, workflows, and a partnership with the catalog vendor Atlan. Check the official announcement before you decide anything. Most courses and interview lists were written before this, so knowing it is a real advantage.

**Why you still learn the concepts**

Companies run Purview today, will migrate during 2027, and every replacement has the same parts: scanning, classification, glossary, lineage, data products, access requests, quality. Learn the parts and not the buttons.

**How a catalog collects**

A scanner with a managed identity reads metadata and samples. Rules classify columns by pattern and column name with a threshold of matches. Incremental scans read changes. Lineage comes from engines: Data Factory copy activities report automatically, Spark by connectors or OpenLineage, SQL by parsing. Gaps are normal. A catalog claiming 100 percent lineage should be tested with one report traced by hand.

**Classification quality**

Pattern rules have false positives: an order number looks like a card number. Use checksums, column names and samples. False negatives: personal data in free text. A person must confirm sensitive domains. Measure precision and recall on a sample. Classification without action is decoration: connect it to masking, retention or labels.

**Sensitivity labels**

Labels such as Confidential come from Purview Information Protection, which continues. They can follow from Fabric items to exported Excel and Power BI. A label may encrypt and restrict. It does not replace row security.

**Federated ownership**

Central team: platform, standards, shared vocabulary. Domains: own data products, descriptions, quality and access approval. Name owners before you scan 50,000 tables. A catalog with no owners becomes a list nobody trusts. Start with twenty important data products.

**Governance as code**

Keep definitions, owners, tags and contracts in Git near the tables, for example dbt YAML or Unity Catalog comments, and publish to the catalog. Then changing the catalog product is an export target change and not a loss of knowledge. The Purview retirement is the best argument for this.

**Migration plan**

Inventory: assets, glossary, classifications, owners, policies, lineage, integrations, users. Choose target by where data lives: OneLake catalog for Fabric, Unity Catalog for Databricks, an independent catalog for many platforms. Export by API early. Move one domain, verify counts and links, train, run both, stop writing in the old, archive. Find scripts that call the old APIs. End with margin before November 2027.

**Alternatives to name**

OneLake catalog, Unity Catalog, DataHub, OpenMetadata, Collibra, Alation, Atlan, Informatica, AWS SageMaker Catalog, Google Knowledge Catalog. Choose by connectors, lineage depth, ownership model, openness of APIs and cost.

**Measuring success**

Share of key assets with owner, description and classification. Time to find data. Access request time. Search success. Incidents where lineage helped. Number of scanned tables is not success.

**Precision and recall of a classifier**

```python
truth = {"email": True, "phone": True, "order_no": False, "notes": True, "city": False}
found = {"email", "phone", "order_no"}
tp = sum(truth[c] for c in found)
print(round(tp / len(found), 2), round(tp / sum(truth.values()), 2))
```

**Output:** 0.67 0.67. The order number is a false alarm and the notes were missed.

**Migration check**

```sql
CREATE TABLE old_terms AS SELECT * FROM (VALUES ('revenue', 'ana'), ('churn', 'rui'), ('margin', NULL)) AS t(term, owner);
CREATE TABLE new_terms AS SELECT * FROM (VALUES ('revenue', 'ana'), ('margin', NULL)) AS t(term, owner);
SELECT o.term, n.term IS NULL AS missing, o.owner IS NULL AS no_owner FROM old_terms o LEFT JOIN new_terms n USING (term) WHERE n.term IS NULL OR o.owner IS NULL ORDER BY o.term;
```

**Result:** churn is missing in the new catalog, margin has no owner

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| Catalog and governance | Fabric OneLake catalog, Unity Catalog, Purview (retiring) | SageMaker Catalog, Glue, Lake Formation | Knowledge Catalog |
| Sensitive data discovery | Purview security tools | Macie | Sensitive Data Protection |
| Lineage | By tool | SageMaker Catalog lineage | Knowledge Catalog lineage |

## Examples

**Python: classify columns by pattern**

```python
import re

samples = {"contact": ["ana@example.com", "rui@example.com"], "city": ["Porto", "Lisboa"]}
pattern = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]+$")
print({c: sum(bool(pattern.match(v)) for v in vals) / len(vals) >= 0.6 for c, vals in samples.items()})
```

**Output:** {'contact': True, 'city': False}

**Python: downstream impact from lineage**

```python
edges = {"raw.orders": ["silver.orders"], "silver.orders": ["gold.sales", "ml.features"], "gold.sales": ["report.daily"]}

def downstream(node):
    out = set()
    for child in edges.get(node, []):
        out |= {child} | downstream(child)
    return out

print(sorted(downstream("silver.orders")))
```

**Output:** ['gold.sales', 'ml.features', 'report.daily']

**SQL: catalog completeness**

```sql
CREATE TABLE assets AS SELECT * FROM (VALUES ('orders', 'sales', 'Orders by customer'), ('customers', NULL, 'Customers'), ('tmp_1', NULL, NULL)) AS t(name, owner, description);
SELECT COUNT(*) AS assets, COUNT(owner) AS with_owner, COUNT(description) AS with_description FROM assets;
```

**Result:** 3 assets, 1 with owner, 2 with description

**Python: inventory before a migration**

```python
items = [("glossary term", True), ("lineage", False), ("owner", True), ("classification rule", True)]
print([name for name, exportable in items if not exportable])
```

**Output:** ['lineage'], in an invented inventory

## Common Pitfalls

- Starting a new project on a retiring product
- Scanning everything before naming owners
- Treating a catalog as access control
- Automatic classification without review

## Interview Questions

**1. What is the state of Purview?**

The data governance part is retiring, with maintenance until 12 November 2027. Security and compliance continue.

**2. What would you do with an existing Purview catalog?**

Inventory, export what is possible, choose the target, move by domain, keep both until checked.

**3. Catalog or access control?**

A catalog describes and finds. Storage and engines enforce. They should be linked, but are not the same.

## Interview Answers in Depth

**What do you know about Purview?**

**Strong answer:** It had catalog and governance, and compliance and security parts. In November 2026 Microsoft announced retirement of the data governance part, maintenance to 12 November 2027, direction Fabric. Security and compliance stay. For an existing customer I would plan migration now, and for a new one choose another catalog.

**Trap:** saying "Purview is dead", as labels and DLP continue.

**How do you start governance in a company?**

**Strong answer:** A business problem, for example wrong revenue numbers. Pick the important data products, name owners, define terms, add quality and access, publish in a catalog, measure. Then extend.

**Follow-up: how do you keep it alive?** In the delivery process: no owner or description means no production release.

**Is lineage from the tool complete?**

**Strong answer:** Rarely. I verify critical reports by hand, add OpenLineage or contracts for gaps, and mark what is unknown.

## Links

- Data Catalogs and Metadata
- Data Lineage
