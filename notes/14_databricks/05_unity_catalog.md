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

## Links

- Access Control: RBAC and ABAC
- Catalogs and Metastores
