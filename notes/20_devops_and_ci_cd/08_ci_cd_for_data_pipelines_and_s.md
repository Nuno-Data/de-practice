# CI-CD for Data Pipelines and Schema Changes

## Summary

Data CI-CD must handle **state**: tables with history cannot be redeployed like code. Changes are tested on isolated copies, schema changes are migrated safely, and backfills are planned.

## Key Concepts

| Topic | Practice |
|---|---|
| Isolated CI schema | Each pull request builds in its own schema |
| Slim CI | Build only changed models and their children |
| Defer | Read unchanged parents from production |
| Schema migration | Versioned scripts or declarative tools |
| Expand and contract | Add new, migrate, then remove old |
| Blue-green tables | Build new version, swap when tested |
| Backfill plan | Rebuild history after logic changes |

- Compare data before and after a change (data diff)
- Table formats with clones or zero-copy copies make CI cheaper

## Deep Dive

**The central difficulty: state**

Application deployment replaces stateless code. Data deployment changes code that operates on existing state: tables with years of history, downstream consumers, incremental models that depend on what was built before. A new column definition applies only to new rows unless you backfill. Dropping a column destroys data. So data CI-CD adds three capabilities: isolated testing against realistic data, safe schema migration, and planned backfills.

**Testing changes in isolation**

Each pull request builds the changed models in a temporary schema. To avoid rebuilding everything, use state comparison: dbt compares the manifest of the change with production's manifest and selects modified models and their children (state:modified+). Unchanged parents are read from production with defer. On platforms with cheap copies, clone the needed production tables into the CI schema. Then run tests and a data diff comparing CI output with production: row counts, key differences, column value changes. The reviewer sees the data impact of the code change, which is the most valuable review information.

**Imperative and declarative migrations**

Imperative: versioned scripts applied in order (Flyway, Liquibase, Alembic). The tool records which ran. Good for OLTP databases and precise control. Declarative: you describe the desired state, and a tool computes the change (Terraform for warehouse objects, SQLMesh and dbt for models, some schema tools). Easier to read but the computed change must be reviewed, because a rename can be computed as drop and create.

**Expand and contract**

Also called parallel change. Expand: add new structures without removing old ones (new column, new table version). Migrate: backfill, dual-write, move readers. Contract: remove old structures when nobody uses them. Each step is a separate deployment and each can be rolled back. This makes zero-downtime schema changes possible and is the answer to almost every "how do you change X safely" question.

**Versioned tables and views**

For bigger changes, build a new table version (orders_v2) next to the old, validate, then switch a view or alias that consumers read. Keep the old version for a period for rollback. dbt model versions formalize this with deprecation dates for consumers.

**Incremental models**

Changing logic of an incremental model affects only new partitions. Options: full refresh (rebuild everything, expensive), targeted backfill of a date range, or accept the change from a date forward and document it. On_schema_change settings decide whether new columns are added, ignored or cause failure. Choose deliberately in each pull request that touches an incremental model.

**Backfills as part of delivery**

A pull request that changes historical logic should state its backfill plan: range, cost estimate, order of models, validation and when consumers will see changed numbers. Run backfills in production with the new code, in chunks, idempotently, with monitoring. Notify consumers because numbers in past reports will change.

**Orchestration changes**

Renaming a task or DAG loses history in the orchestrator and can trigger catchup runs. Adding a task to a DAG with past runs may run it for old intervals. Review DAG changes with these effects in mind.

**Write-audit-publish in deployment**

Build into a staging location, test, then swap atomically. Applied per deployment, this means a failed deployment never exposes bad data.

**Plan the migration of a rename**

```python
steps = ["add column email", "backfill email from mail", "write both columns", "move readers to email", "stop writing mail", "drop mail"]
releases = [steps[:3], steps[3:4], steps[4:]]
for i, r in enumerate(releases, 1):
    print(i, r)
```

**Output:** release 1 adds, backfills and dual-writes, release 2 moves readers, release 3 stops writing and drops. Each release can be rolled back alone.

**Incremental logic change affects only new rows**

```sql
CREATE TABLE fct AS SELECT * FROM (VALUES (DATE '2026-12-01', 100.0, 100.0), (DATE '2026-12-02', 200.0, 200.0)) AS t(day, gross, revenue);
INSERT INTO fct SELECT DATE '2026-12-03', 123.0, 123.0 / 1.23;
SELECT day, revenue FROM fct ORDER BY day;
```

**Result:** 100.0, 200.0, 100.0. The new net-of-tax logic applies only from 3 December: history needs a backfill or the trend is wrong.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Cheap copies for CI | Redshift data sharing, Iceberg branches | BigQuery table clones, snapshots |
| Migration tools | Flyway, Liquibase on CodeBuild | Same, Dataform for BigQuery |

## Examples

**Python: which models slim CI builds**

```python
children = {"stg_orders": ["int_orders"], "int_orders": ["fct_sales", "fct_returns"], "fct_sales": ["mart_kpi"], "fct_returns": [], "mart_kpi": [], "dim_store": ["fct_sales"]}

def downstream(m):
    return [m] + [x for c in children[m] for x in downstream(c)]

print(sorted(set(downstream("int_orders"))))
```

**Output:** ['fct_returns', 'fct_sales', 'int_orders', 'mart_kpi']. Like dbt build --select state:modified+.

**SQL: expand and contract a column rename**

```sql
CREATE TABLE customers (id INTEGER, mail VARCHAR);
INSERT INTO customers VALUES (1, 'ana@example.com');
ALTER TABLE customers ADD COLUMN email VARCHAR;
UPDATE customers SET email = mail;
SELECT id, mail, email FROM customers;
```

**Result:** both columns present. Readers move to email, then mail is dropped in a later release.

**SQL: data diff before merging**

```sql
CREATE TABLE prod_sales AS SELECT * FROM (VALUES ('PT', 100), ('ES', 80)) AS t(country, revenue);
CREATE TABLE ci_sales AS SELECT * FROM (VALUES ('PT', 100), ('ES', 95), ('FR', 10)) AS t(country, revenue);
SELECT COALESCE(p.country, c.country) AS country, p.revenue AS prod, c.revenue AS ci FROM prod_sales p FULL JOIN ci_sales c USING (country) WHERE p.revenue IS DISTINCT FROM c.revenue ORDER BY country;
```

**Result:** ES 80 to 95 and FR new. The reviewer checks that these changes are intended.

## Common Pitfalls

- Testing changes directly in production schemas
- Renaming a column in one step and breaking readers
- Forgetting to backfill history after a logic change
- Full rebuilds of everything for every pull request

## Interview Questions

**1. How is CI-CD for data different from applications?**

Data has state and history, so changes need isolated builds, migrations, data diffs and backfills.

**2. How do you rename a column safely?**

Expand and contract: add the new column, fill and dual-write, move readers, then remove the old one.

**3. What is slim CI?**

Building and testing only changed models and their dependents, reading unchanged parents from production.

## Interview Answers in Depth

**How do you test a change to a dbt model before merging?**

**Strong answer:** CI builds the modified model and its children in a pull request schema, deferring unchanged parents to production, runs data and unit tests, and posts a data diff against production. Reviewers approve both code and data impact.

**Follow-up: and if the model is incremental?** CI uses a full build on a sample or clone, and the pull request states the backfill plan.

**How do you deploy a breaking schema change without downtime?**

**Strong answer:** Expand and contract over several releases, or a new versioned table with a view switch and a deprecation period for consumers.

**Trap:** renaming in place and fixing consumers after they break.

**What do you do after changing historical business logic?**

**Strong answer:** Plan and run a chunked, idempotent backfill with validation, and tell consumers that past numbers change.

## Links

- Deployment, CI and Slim CI
- Schema Evolution
