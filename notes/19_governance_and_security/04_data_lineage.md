# Data Lineage

## Summary

Lineage shows **where data comes from, how it is transformed and where it goes**. It is used for impact analysis, root cause analysis, compliance and trust.

## Key Concepts

| Level | Shows |
|---|---|
| Table level | Which tables feed which |
| Column level | Which source columns build a field |
| Job level | Which runs read and wrote what |
| Business level | Systems and data products |

- Sources of lineage: SQL parsing, dbt manifest, engine events, OpenLineage
- Upstream: for root cause. Downstream: for impact

## Deep Dive

**Three questions lineage answers**

Impact: if I change or break this column, which tables, dashboards, models and people are affected? Root cause: this report is wrong, where upstream did it start? Compliance: where does this personal data flow, and can we prove it was deleted everywhere? Different questions need different detail, and that decides how you collect lineage.

**How lineage is collected**

Static parsing: read SQL (models, views, stored procedures) and derive inputs and outputs. dbt's manifest gives exact model-level lineage for free. Query log parsing: read the warehouse's history of executed queries, which also covers ad hoc and tool-generated SQL. Runtime events: engines report what they actually read and wrote during a run. OpenLineage is the open standard for these events, with integrations for Airflow, Spark, dbt, Flink and others, and Marquez as a reference backend. Manual: for systems with no integration, documented edges. A mature setup combines all.

**Column-level lineage**

Table-level says fct_sales depends on stg_customers. Column-level says fct_sales.region comes from stg_customers.country through a mapping. Needed for: privacy (where does email end up), impact of dropping a column, and explaining a metric. Parsing SQL for column lineage is hard: SELECT *, CTEs, window functions, UDFs and dynamic SQL. Good parsers (such as sqlglot) handle much of it, but expect gaps.

**Where lineage breaks**

Python and notebooks doing pandas transformations, files copied by scripts, data moved by spreadsheets, BI tools with their own logic, external SaaS. Each gap is a place where impact analysis gives a false sense of safety. Mark unknown edges explicitly and prioritize closing gaps on tier 1 paths.

**Using lineage in development**

In a pull request that changes a model, show downstream assets and their owners automatically. dbt state comparison plus lineage lets CI build and test only changed models and children. Warn when a change touches a certified dashboard. This prevents incidents instead of explaining them.

**Using lineage in incidents**

Walk upstream from the failing asset, checking each node's health. The first unhealthy node with healthy parents is the likely cause. Then walk downstream to list who to inform. Observability tools automate this.

**Lineage for compliance**

Regulators and auditors ask: which systems hold personal data of customers, where does financial data come from for this report (data lineage is explicit in banking rules such as BCBS 239). Lineage with classification tags lets you answer for all sensitive columns. For erasure requests, lineage from source tables to all derived tables shows where to delete.

**Business lineage**

Executives need systems, not tables: CRM to lakehouse to finance mart to board report. Summarize technical lineage into a business view per data product.

**Pitfalls in tooling**

Lineage graphs with thousands of nodes are unreadable. Filter by depth, by tier, and by asset type. Show only paths relevant to the question.

**Find the likely root cause**

```python
parents = {"dash": ["fct"], "fct": ["stg_a", "stg_b"], "stg_a": ["raw_a"], "stg_b": ["raw_b"], "raw_a": [], "raw_b": []}
healthy = {"dash": False, "fct": False, "stg_a": True, "stg_b": False, "raw_a": True, "raw_b": True}
print([n for n in parents if not healthy[n] and all(healthy[p] for p in parents[n])])
```

**Output:** ['stg_b']. Its parents are healthy, so the problem started there.

**Where does a personal column flow**

```python
col_edges = {"crm.email": ["stg.customer_email"], "stg.customer_email": ["mart.customer_contact", "ml.features_hash"], "mart.customer_contact": ["export.partner_file"]}

def flows(c):
    return [x for n in col_edges.get(c, []) for x in [n] + flows(n)]

print(flows("crm.email"))
```

**Output:** ['stg.customer_email', 'mart.customer_contact', 'export.partner_file', 'ml.features_hash']. The partner export also needs erasure handling.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Lineage | SageMaker Catalog lineage (OpenLineage based) | Knowledge Catalog lineage |
| Pipeline events | Glue, MWAA with OpenLineage | Dataflow, Composer, BigQuery lineage |

## Examples

**Python: upstream and downstream**

```python
edges = [("raw.orders", "stg.orders"), ("raw.customers", "stg.customers"), ("stg.orders", "fct.sales"), ("stg.customers", "fct.sales"), ("fct.sales", "dash.revenue")]

def walk(node, forward):
    nxt = [b if forward else a for a, b in edges if (a if forward else b) == node]
    return sorted(set(nxt + [x for n in nxt for x in walk(n, forward)]))

print(walk("fct.sales", False), walk("stg.orders", True))
```

**Output:** ['raw.customers', 'raw.orders', 'stg.customers', 'stg.orders'] ['dash.revenue', 'fct.sales']

**Python: table lineage from SQL (naive parsing)**

```python
import re

sql = "INSERT INTO mart.sales SELECT o.id, c.name FROM stg.orders o JOIN stg.customers c ON o.cid = c.id"
target = re.search(r"INSERT INTO (\S+)", sql).group(1)
sources = re.findall(r"(?:FROM|JOIN) (\S+)", sql)
print(sources, "->", target)
```

**Output:** ['stg.orders', 'stg.customers'] -> mart.sales. Real tools use full SQL parsers.

**OpenLineage run event (simplified)**

```text
{"eventType": "COMPLETE",
 "job": {"namespace": "airflow", "name": "load_sales"},
 "inputs": [{"namespace": "warehouse", "name": "stg.orders"}],
 "outputs": [{"namespace": "warehouse", "name": "mart.sales"}]}
```

## Common Pitfalls

- Trusting lineage as complete
- Lineage only at table level for privacy questions
- Hand-drawn diagrams that go out of date
- Ignoring logic in notebooks and scripts

## Interview Questions

**1. Why is lineage useful?**

Impact analysis before changes, root cause in incidents, audits and privacy requests.

**2. How is lineage collected?**

By parsing SQL and query logs, reading dbt manifests, and events from engines such as OpenLineage.

**3. Why column-level lineage?**

To know which reports use a personal or changed column.

## Interview Answers in Depth

**How would you implement lineage across Airflow, Spark, dbt and a BI tool?**

**Strong answer:** dbt manifest for model lineage, OpenLineage integrations in Airflow and Spark for runtime events, query log parsing in the warehouse, the BI tool's API for dashboards, all sent to one catalog. Column-level for tier 1 and sensitive data. Unknown edges marked.

**Follow-up: what about Python scripts?** Emit OpenLineage events from the scripts or wrap them in an operator that does.

**How does lineage help before a change?**

**Strong answer:** CI shows downstream assets and owners, builds and tests affected models, and warns on certified dashboards.

**Trap:** checking lineage only after the incident.

**Why is column lineage harder?**

**Strong answer:** SQL features like SELECT *, expressions, UDFs and dynamic SQL make exact mapping difficult, and code outside SQL is invisible to parsers.

## Links

- Data Observability
- ref, Lineage and the DAG
