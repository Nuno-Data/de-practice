# Data Catalogs and Metadata

## Summary

A data catalog is **a searchable inventory of data assets with technical, business and operational metadata**, so people can find, understand and trust data.

## Key Concepts

| Metadata type | Examples |
|---|---|
| Technical | Schema, types, location, format, partitions |
| Business | Description, glossary term, owner, domain |
| Operational | Freshness, run history, quality results, usage |
| Governance | Classification, retention, access policy |
| Social | Ratings, questions, popular queries |

- Technical catalogs (metastores) serve engines: Hive Metastore, Glue, Unity Catalog, Iceberg REST catalogs
- Business catalogs serve people: search, glossary, lineage
- Microsoft Purview data governance is being retired (maintenance until 12 November 2027)

## Deep Dive

**Two kinds of catalog**

Engines need a technical catalog, or metastore: table name to schema, location, format, partitions and current snapshot. Hive Metastore, Glue Data Catalog, Unity Catalog, Polaris and other Iceberg REST catalogs do this. Without it, Spark cannot find a table. People need a business catalog: search, descriptions, owners, glossary, lineage, quality status, usage. DataHub, OpenMetadata, Collibra, Alation, Atlan, SageMaker Catalog, Knowledge Catalog and the OneLake catalog do this. Some products do both. Mixing up the two is a common interview mistake.

**Why the technical catalog matters for correctness**

For open table formats the catalog holds the pointer to the current metadata. Iceberg commits by atomically swapping that pointer in the catalog. Two engines using different catalogs for the same table can corrupt it or see different versions. One catalog per table, shared by all engines, is the rule. This is why the Iceberg REST catalog standard became important: many engines can talk to one catalog.

**What metadata matters most**

For a person deciding whether to use a table: what one row means (grain), how fresh it is, who owns it, whether tests pass, which columns are sensitive, how it is calculated, and who else uses it. A description that says "customer table" helps nobody. "One row per customer account, including closed accounts, updated daily at 05:00 from CRM, email is confidential" helps.

**Active metadata**

Metadata used by machines, not only displayed: classification tags drive masking, freshness drives alerts, usage drives cost cleanup, lineage drives impact analysis in pull requests. Modern catalogs push metadata into tools through APIs and events. This is what makes a catalog more than a wiki.

**Keeping it alive**

Harvest technical metadata automatically from warehouses, lakes, orchestrators and BI tools. Generate business metadata from code: dbt descriptions and meta, table comments, contracts in YAML. Curate only what cannot be generated, mainly for important assets. Show popularity to guide people to the trusted tables and mark certified ones. Deprecate and hide unused assets.

**Glossary**

Business terms with definitions, owners and links to the columns and metrics that implement them. "Active customer: placed an order in the last 90 days." The glossary is where conflicting definitions are resolved. Linking terms to columns allows searching by business word.

**Search and trust**

Most catalog value comes from search. Rank by usage, certification and quality. Show a badge for certified assets so new analysts do not build on a scratch table. The worst outcome is a catalog that confirms there are five customer tables without telling which one to use.

**Choosing a catalog**

Connectors to your sources, lineage depth (column level, across tools), API openness, metadata model flexibility, access request workflows, cost, and vendor stability. The Purview retirement announced in November 2026 is a reminder: prefer catalogs that can import from code and export everything, so that a product change does not lose years of curation.

**Measuring the catalog**

Search success rate, share of tier 1 assets with complete metadata, number of questions answered without asking the data team, and active users. Number of assets indexed is not a success metric.

**Generate metadata from code**

```python
dbt_like = {"models": [{"name": "fct_sales", "description": "One row per order line", "meta": {"owner": "sales", "tier": 1}, "columns": {"customer_email": {"tags": ["confidential"]}}}]}
for m in dbt_like["models"]:
    sensitive = [c for c, v in m["columns"].items() if "confidential" in v.get("tags", [])]
    print(m["name"], m["meta"]["owner"], m["meta"]["tier"], sensitive)
```

**Output:** fct_sales sales 1 ['customer_email']. A catalog can import this on every deploy.

**Rank search results by trust**

```python
results = [("customers_v2_tmp", 3, False), ("dim_customer", 120, True), ("customers_old", 40, False)]
print([name for name, queries, certified in sorted(results, key=lambda r: (not r[2], -r[1]))])
```

**Output:** ['dim_customer', 'customers_old', 'customers_v2_tmp']. Certified and popular first.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Technical catalog | Glue Data Catalog | BigQuery metadata, Lakehouse runtime catalog |
| Business catalog | SageMaker Catalog | Knowledge Catalog (formerly Dataplex) |
| Open source | DataHub, OpenMetadata, Amundsen | Same |

## Examples

**SQL: technical metadata from information_schema**

```sql
CREATE TABLE orders (id INTEGER, amount DECIMAL(10, 2), created_at TIMESTAMP);
SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'orders' ORDER BY ordinal_position;
```

**Result:** id INTEGER, amount DECIMAL(10,2), created_at TIMESTAMP

**Python: simple catalog search**

```python
catalog = [
    {"name": "fct_sales", "desc": "daily revenue by store", "tags": ["sales", "gold"]},
    {"name": "dim_store", "desc": "store attributes", "tags": ["sales"]},
    {"name": "raw_clicks", "desc": "web click events", "tags": ["web"]},
]
q = "revenue"
print([a["name"] for a in catalog if q in a["desc"] or q in a["tags"]])
```

**Output:** ['fct_sales']

**SQL: comments as business metadata**

```sql
COMMENT ON TABLE orders IS 'One row per order. Amount in EUR incl. VAT.';
SELECT comment FROM duckdb_tables() WHERE table_name = 'orders';
```

**Result:** One row per order. Amount in EUR incl. VAT.

## Common Pitfalls

- A catalog filled automatically but never curated
- Descriptions that repeat the column name
- Metadata kept apart from code, so it drifts
- Choosing a product that is being retired

## Interview Questions

**1. Technical or business catalog?**

A technical catalog tells engines where and how data is stored. A business catalog helps people find and understand it.

**2. How do you keep metadata current?**

Generate it from code and pipelines, such as dbt docs and table comments, and assign owners to curate.

**3. What makes a catalog useful?**

Good search, trusted descriptions, owners, quality status and lineage for important assets.

## Interview Answers in Depth

**What is the difference between a metastore and a data catalog?**

**Strong answer:** A metastore is the technical catalog engines use to find tables, schemas and current snapshots. A data catalog is for people to find, understand and trust data, with descriptions, owners, lineage and quality. Some products combine both.

**Follow-up: why must all engines use one catalog for an Iceberg table?** Commits swap a pointer in the catalog. Two catalogs means two different ideas of the current version.

**How do you make a catalog useful and not a graveyard?**

**Strong answer:** Automatic harvesting, metadata generated from code, curation focused on important assets, certification, usage-based ranking, owners notified of gaps, and integration into tools people already use.

**Trap:** promising to document every table manually.

**Which catalog would you choose?**

**Strong answer:** Based on sources and engines, lineage needs, openness of APIs and export, workflows and cost. I would avoid products being retired, such as Purview's data governance part.

## Links

- Catalogs and Metastores
- Governance: Microsoft Purview
