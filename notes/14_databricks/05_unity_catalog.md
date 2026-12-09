# Unity Catalog

## Summary

Unity Catalog organizes and governs assets using a **catalog.schema.object** hierarchy. It controls access, ownership, lineage and data locations.

## Key Concepts

| Object | Purpose |
|---|---|
| Metastore | Top-level governance boundary |
| Catalog | Data domain or environment |
| Schema | Group of objects |
| Table and view | Structured data |
| Volume | Governed files |
| External location | Approved cloud path |

- Reading a table also needs use privileges on its parent catalog and schema
- Grant access to groups rather than individuals
- Views can limit exposed rows or columns

## Deep Dive

**The problem**

Before: each workspace had its Hive metastore, and permissions on files were given by cloud roles attached to clusters. Everyone on a cluster had the same access. Copying data between workspaces was normal, lineage absent. Unity Catalog gives one catalog per region and account, identity per user, and access that is checked on the object.

**Names and what each level is for**

catalog.schema.object. Catalog: environment or domain (prod, dev, finance). Schema: subject or layer. Objects: tables, views, volumes (files), functions, models. Many teams use catalog per environment and domain, such as prod_sales. Choose early because names spread in code.

**How privileges combine**

To read a table you need USE CATALOG, USE SCHEMA, and SELECT. Granted at a higher level, privileges are inherited by current and future objects below. So SELECT on a catalog opens everything in it, including tables created next year. Grant at schema level to groups. Deny does not exist in general: you cannot give all and forbid one. This answer is frequently missed.

**Ownership and MANAGE**

An owner can do everything and give access. Set owners to groups, as a person leaves. Owners of production objects should be service principals or admin groups.

**Row and column security**

Row filters and column masks are functions attached to a table, evaluated for each user, or attribute-based policies by tags for many tables. Alternative: views with is_account_group_member(). Test with a user in the group, one outside, and an administrator. Cost: complex filters may prevent pushdown. Some compute types must be used so that filters are applied.

**Storage credentials and external locations**

A credential is a cloud role. An external location joins a path and a credential. With these, users never hold cloud keys. Volumes give governed access to files: /Volumes/catalog/schema/volume/file. Do not mount buckets in the old way (DBFS mounts), since mounts are visible to all users in the workspace.

**Lineage and audit**

Table and column lineage is captured from queries on the platform. Audit logs say who read what. System tables expose both by SQL: which tables had no reader in 90 days, who read salary. Lineage misses work outside.

**Lakehouse Federation**

Registers external databases as foreign catalogs, read-only queries with pushdown. Good for exploration and migration.

**Migration from Hive metastore**

Inventory, choose naming, create managed tables by deep clone or upgrade external ones, convert mounts to volumes, replace cluster roles by grants, rewrite code for three-level names, run both in parallel, then stop the old metastore. The hard part is code with two-part names and low-level APIs.

**Permission as code**

Grants in Terraform or bundles, reviewed. Manual grants drift. Report difference weekly.

**Common mistakes**

Everything in one catalog main. Personal owners. ALL PRIVILEGES to all users. Direct bucket access left in place, so the catalog is only a suggestion.

**Privilege inheritance**

```python
grants = {("analysts", "prod"): {"USE CATALOG"}, ("analysts", "prod.sales"): {"USE SCHEMA", "SELECT"}, ("interns", "prod.sales.orders"): {"SELECT"}}

def has(group, privilege, obj):
    parts = obj.split(".")
    return any(privilege in grants.get((group, ".".join(parts[:i])), set()) for i in range(1, len(parts) + 1))

def can_read(group, table):
    c, s, _ = table.split(".")
    return has(group, "USE CATALOG", c) and has(group, "USE SCHEMA", f"{c}.{s}") and has(group, "SELECT", table)

print(can_read("analysts", "prod.sales.orders"), can_read("analysts", "prod.sales.table_of_next_year"), can_read("interns", "prod.sales.orders"))
```

**Output:** True True False. Inheritance includes future tables, and SELECT alone is not enough.

**A row filter for each user**

```sql
CREATE OR REPLACE TABLE sales AS SELECT * FROM (VALUES ('PT', 10), ('ES', 20), ('PT', 5)) AS t(country, amount);
CREATE OR REPLACE TABLE access AS SELECT * FROM (VALUES ('ana', 'PT'), ('boss', 'PT'), ('boss', 'ES')) AS t(username, country);
SELECT a.username, SUM(s.amount) AS visible FROM access AS a JOIN sales AS s USING (country) GROUP BY a.username ORDER BY a.username;
```

**Result:** ana sees 15 and boss sees 35.

## AWS and GCP

| Governance | AWS alternative | GCP alternative |
|---|---|---|
| Data access | Lake Formation | IAM and data policies |
| Catalog | Glue Data Catalog | Knowledge Catalog and Lakehouse runtime catalog |

## Examples

**Python: permission hierarchy (simulation)**

```python
grants = {("main", "USE CATALOG"), ("main.sales", "USE SCHEMA"), ("main.sales.orders", "SELECT")}
needed = {("main", "USE CATALOG"), ("main.sales", "USE SCHEMA"), ("main.sales.orders", "SELECT")}
print(needed <= grants, needed <= grants - {("main.sales", "USE SCHEMA")})
```

**Output:** True False

**SQL: a limited view in DuckDB**

```sql
CREATE TABLE customers AS SELECT * FROM (VALUES (1, 'Ana', 'ana@example.com', 'north'), (2, 'Rui', 'rui@example.com', 'south')) AS t(id, name, email, region);
CREATE VIEW north_customers AS SELECT id, name FROM customers WHERE region = 'north';
SELECT * FROM north_customers;
```

**Result:** (1, Ana). The practice view does not enforce user permissions.

**Databricks SQL: grants**

```text
GRANT USE CATALOG ON CATALOG main TO `analysts`;
GRANT USE SCHEMA ON SCHEMA main.sales TO `analysts`;
GRANT SELECT ON TABLE main.sales.orders TO `analysts`;
SHOW GRANTS ON TABLE main.sales.orders;
```

**Python: check fully qualified names**

```python
def valid(name):
    return len(name.split(".")) == 3 and all(name.split("."))

print(valid("main.sales.orders"), valid("sales.orders"))
```

**Output:** True False

## Common Pitfalls

- Granting only SELECT without parent privileges
- Using broad groups for sensitive data
- Giving direct storage access

## Interview Questions

**1. What is the Unity Catalog hierarchy?**

Catalog, schema and object within a metastore.

**2. What is a volume?**

A governed place for files.

**3. How do you grant table access?**

Grant needed use privileges on parents and SELECT on the table.

## Interview Answers in Depth

**What does Unity Catalog solve?**

**Strong answer:** One governance layer over workspaces: names, identity-based access, storage credentials, lineage, audit and sharing for tables, files and models. It replaces per-cluster cloud roles and per-workspace metastores.

**Follow-up: what breaks it?** Users who can read storage directly or use unsupported compute.

**A user has SELECT but gets a permission error. Why?**

**Strong answer:** Missing USE CATALOG or USE SCHEMA, a wrong group membership or account versus workspace group, a view whose owner lost access, or compute in a mode without Unity Catalog support.

**Trap:** granting ALL PRIVILEGES to test.

**How do you restrict rows per region?**

**Strong answer:** A row filter function or policy with a mapping table, granted to groups, tested with several identities, and performance checked. For few variants, views are simple.

## Links

- Access Control: RBAC and ABAC
- Catalogs and Metastores
