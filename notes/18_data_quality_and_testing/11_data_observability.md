# Data Observability

## Summary

Data observability is **continuous visibility into the health of data and pipelines**: freshness, volume, schema, distribution and lineage, with alerts and context to find the cause fast.

## Key Concepts

| Pillar | Watches |
|---|---|
| Freshness | Is data up to date? |
| Volume | Is the amount normal? |
| Schema | Did structure change? |
| Distribution | Are values normal? |
| Lineage | What is upstream and downstream? |

- Monitoring checks known questions. Observability helps answer new ones
- Metadata from query logs and catalogs is often enough
- OpenLineage is an open standard for lineage events

## Deep Dive

**Why it became a category**

Data stacks grew to thousands of tables, many tools and many owners. Explicit tests cover what someone thought of, and only on tables someone wrote them for. Observability tools collect metadata automatically from warehouses, query logs, orchestrators and catalogs, then monitor freshness, volume and schema everywhere, add learned anomaly detection, and connect alerts with lineage. The promise is coverage without writing every test by hand.

**The five pillars in practice**

Freshness and volume come from table metadata and query logs at almost no cost. Schema comes from information schema snapshots: diff each day. Distribution needs queries on the data, so it is applied to selected columns. Lineage comes from parsing SQL in query logs, from dbt manifests, and from OpenLineage events emitted by Airflow, Spark and other tools. Together they answer: what broke, when, how badly, where it came from, and who is affected.

**Lineage depth**

Table-level lineage shows which tables feed which. Column-level lineage shows which source column ends up in a report field: needed for impact analysis of a column change and for privacy. Lineage from parsing SQL misses logic in Python or external tools. OpenLineage fills gaps with events from runtimes. Lineage is never complete: mark unknown edges and verify critical paths.

**From alert to root cause**

A good incident view shows: the failing asset, expected and observed values, upstream assets with their status (often the first failing upstream is the cause), recent changes (deploys, schema changes, job failures), and downstream impact including dashboards and their users. This turns hours of searching into minutes. It is the main reason teams buy tools.

**Build or buy**

Build: freshness and volume checks from information schema, dbt tests, Airflow callbacks, a metrics table and a dashboard. Cheap and transparent, but limited in anomaly detection and lineage. Buy: commercial tools (Monte Carlo and others) or open source projects (Elementary for dbt, OpenLineage with Marquez, data diff tools). Decide by number of assets, team capacity, and how much incident time costs. Start with the most important assets either way.

**Data observability and data quality**

Quality is the property, observability is how you see it. Tests express known expectations. Observability detects unknown problems and gives context. Service levels connect both: each data product has indicators (freshness, test pass rate, completeness) and objectives, and observability reports them.

**Pipeline observability**

Data health depends on job health: durations, retries, resource use, queue time, costs. Orchestrator metrics and logs (Airflow, Dagster, cloud schedulers) with OpenTelemetry tracing across services help. A job slowly getting slower predicts a future freshness breach.

**Organizational side**

Ownership metadata is the most important input: an alert without an owner is noise. Route alerts by domain to team channels, with on-call only for tier 1. Review incidents weekly. Publish health status to data consumers, which builds trust.

**Privacy and cost**

Observability tools read metadata and sometimes samples: check what leaves your environment. Distribution monitoring on large tables costs compute: sample and limit to important columns.

**Find the first failing upstream**

```python
upstream = {"dash.revenue": ["fct.sales"], "fct.sales": ["stg.orders", "dim.store"], "stg.orders": ["raw.orders"], "dim.store": [], "raw.orders": []}
status = {"dash.revenue": "bad", "fct.sales": "bad", "stg.orders": "bad", "raw.orders": "bad", "dim.store": "ok"}

def root(node):
    bad_parents = [p for p in upstream[node] if status[p] == "bad"]
    return root(bad_parents[0]) if bad_parents else node

print(root("dash.revenue"))
```

**Output:** raw.orders. Fix the source of the problem, not the dashboard.

**Metadata-only freshness for many tables**

```sql
CREATE TABLE table_meta AS SELECT * FROM (VALUES ('fct.sales', TIMESTAMP '2026-12-04 07:50', 120), ('dim.store', TIMESTAMP '2026-12-01 02:00', 1440), ('stg.orders', TIMESTAMP '2026-12-04 08:30', 60)) AS t(name, last_modified, max_age_min);
SELECT name FROM table_meta WHERE date_diff('minute', last_modified, TIMESTAMP '2026-12-04 09:00') > max_age_min;
```

**Result:** dim.store. One query over metadata checks every table without reading data.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Pipeline logs and metrics | CloudWatch | Cloud Logging, Cloud Monitoring |
| Lineage | SageMaker Catalog lineage | Knowledge Catalog lineage |
| Data quality results | Glue Data Quality | Knowledge Catalog data quality |

## Examples

**SQL: schema change detection**

```sql
CREATE TABLE snap_yesterday AS SELECT * FROM (VALUES ('orders', 'id', 'INTEGER'), ('orders', 'amount', 'DECIMAL'), ('orders', 'note', 'VARCHAR')) AS t(tbl, col, typ);
CREATE TABLE snap_today AS SELECT * FROM (VALUES ('orders', 'id', 'INTEGER'), ('orders', 'amount', 'VARCHAR'), ('orders', 'channel', 'VARCHAR')) AS t(tbl, col, typ);
SELECT COALESCE(y.col, t.col) AS col, y.typ AS was, t.typ AS now FROM snap_yesterday y FULL JOIN snap_today t USING (tbl, col) WHERE y.typ IS DISTINCT FROM t.typ ORDER BY col;
```

**Result:** amount DECIMAL to VARCHAR, channel added, note removed

**Python: downstream impact from lineage**

```python
lineage = {"raw.orders": ["stg.orders"], "stg.orders": ["fct.sales"], "fct.sales": ["dash.revenue", "ml.forecast"]}

def impacted(node):
    out = []
    for child in lineage.get(node, []):
        out += [child] + impacted(child)
    return out

print(impacted("raw.orders"))
```

**Output:** ['stg.orders', 'fct.sales', 'dash.revenue', 'ml.forecast']

**Python: health summary**

```python
tables = {"fct.sales": {"fresh": True, "volume": True, "schema": False}, "dim.customer": {"fresh": True, "volume": True, "schema": True}}
print({t: "unhealthy" if not all(c.values()) else "ok" for t, c in tables.items()})
```

**Output:** {'fct.sales': 'unhealthy', 'dim.customer': 'ok'}

## Common Pitfalls

- Buying a tool before defining important assets and owners
- Alerts without lineage, so nobody knows the impact
- Monitoring every table equally
- Ignoring schema changes until a job fails

## Interview Questions

**1. Monitoring or observability?**

Monitoring watches known metrics. Observability gives enough signals and context to explain new failures.

**2. What are the pillars?**

Freshness, volume, schema, distribution and lineage.

**3. Why does lineage matter?**

It shows the impact of a problem and helps find its source.

## Interview Answers in Depth

**How would you build observability for a warehouse with 3,000 tables?**

**Strong answer:** Ownership and tiers first. Automatic freshness, volume and schema monitoring from metadata on all tables, distribution and explicit tests on tier 1, lineage from dbt and query logs plus OpenLineage, alerts routed by owner with grouping by root cause, and a health page for consumers.

**Follow-up: build or buy?** I would start with what dbt and metadata give, and buy when incident time or coverage gaps justify the cost.

**What is the difference between monitoring and observability?**

**Strong answer:** Monitoring checks predefined signals. Observability collects enough signals and context to answer questions you did not predict, such as why this number changed.

**How does lineage help in an incident?**

**Strong answer:** It finds the first failing upstream asset, which is likely the cause, and lists affected downstream reports and users to inform.

**Trap:** trusting lineage as complete.

## Links

- Data Lineage
- Monitoring, Alerting and SLAs
