# Row and Column-Level Security

## Summary

Row-level security **filters which rows** a user sees. Column-level security **hides or masks columns**. Together they let many users share one table safely.

## Key Concepts

| Control | Effect | Example |
|---|---|---|
| Row policy | Filter added to every query | Store managers see their stores |
| Column grant | Column not readable | No access to salary |
| Column masking | Value replaced for some users | Email shown as a***@x.com |
| Secure view | View with filter, base table hidden | Older pattern |

- Policies are enforced by the engine. Direct file access bypasses them
- Test policies as each role

## Deep Dive

**Why policies in the engine**

The old pattern was one view per audience: sales_view_porto, sales_view_lisboa. Hundreds of views, each a copy of logic to maintain, and the base table still readable by someone. Engine policies attach to the table itself, so every query, tool and view is filtered the same way. One table, one policy, many audiences.

**How row policies work**

The engine adds a predicate to every query on the table, based on the current user or group: WHERE region IN (regions of current user). Implemented as row access policies in BigQuery and Snowflake, row filter functions in Unity Catalog, RLS policies in Redshift and PostgreSQL, data filters in Lake Formation. The best design uses a mapping table (user or group to allowed values) maintained by owners, rather than hard-coded values in policy text. Then access changes are data changes, not code deploys.

**Column controls**

Remove: the user cannot select the column at all, and SELECT * fails or omits it depending on the engine. Mask: the column returns a transformed value, such as null, partial value, hash, or a default. Masking allows joins and counts on hashed values without revealing raw data. Choose masking when the column is needed structurally, removal when it is not needed at all.

**Inference attacks**

A user who sees masked salaries but can filter WHERE salary > 100000 learns the true range. Some engines apply the mask before filters, others do not: test it. Aggregates over small groups reveal individuals. Row filters can leak through other tables: a filtered orders table joined to an unfiltered payments table shows payments of hidden orders. Apply policies to all related tables.

**Bypass paths**

Direct object storage access reads files without any policy. Other engines reading the same files may not enforce the policy, for example Spark reading Delta files that BigQuery or Fabric governs. Copies: a user with access creates a table without the policy and shares it. Exports and extracts. Controls: no direct storage rights for users, credential vending only through the governing catalog, policies applied to derived tables by tag propagation, and monitoring of exports.

**Performance**

Policies add predicates and sometimes joins to mapping tables on every query. Keep mapping tables small and indexed or clustered, use simple predicates on partition or clustering columns, and avoid policy functions calling external services. Test query plans with the policy applied.

**Testing policies**

Write tests that run queries as each role and compare results with expectations: the Porto manager sees 2 stores, the auditor sees all, the intern sees none. Run them in CI when policies change. Policies without tests eventually expose or hide data by accident.

**Admins and owners**

Many engines exempt table owners or admins from policies. Make sure production tables are owned by service principals, not by people, and that admin roles are few and logged.

**Policies on the table apply to every query**

```sql
CREATE TABLE orders AS SELECT * FROM (VALUES (1, 'Porto', 10), (2, 'Lisboa', 20), (3, 'Porto', 30)) AS t(id, store, amount);
CREATE TABLE access_map AS SELECT * FROM (VALUES ('ana', 'Porto')) AS t(usr, store);
CREATE MACRO orders_for(u) AS TABLE SELECT o.* FROM orders o WHERE o.store IN (SELECT store FROM access_map WHERE usr = u);
SELECT COUNT(*), SUM(amount) FROM orders_for('ana');
```

**Result:** 2 orders, 40. A table macro imitates a policy here, while real engines attach it to the table itself.

**A related table leaks hidden rows**

```sql
CREATE TABLE payments AS SELECT * FROM (VALUES (1, 10), (2, 20), (3, 30)) AS t(order_id, paid);
SELECT COUNT(*) AS visible_orders, (SELECT COUNT(*) FROM payments) AS visible_payments FROM orders_for('ana');
```

**Result:** 2 orders but 3 payments. The payments table needs the same policy.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Row filter | Lake Formation data filters, Redshift RLS | BigQuery row access policies |
| Column control | Lake Formation column permissions, Redshift masking | BigQuery policy tags and data masking |

## Examples

**SQL: row filter through a mapping table**

```sql
CREATE TABLE sales AS SELECT * FROM (VALUES ('Porto', 100), ('Lisboa', 200), ('Faro', 50)) AS t(store, amount);
CREATE TABLE user_stores AS SELECT * FROM (VALUES ('ana', 'Porto'), ('ana', 'Faro'), ('rui', 'Lisboa')) AS t(usr, store);
SELECT s.* FROM sales s JOIN user_stores u USING (store) WHERE u.usr = 'ana' ORDER BY store;
```

**Result:** Faro 50, Porto 100

**SQL: column masking by role**

```sql
CREATE TABLE customers AS SELECT * FROM (VALUES (1, 'ana@example.com')) AS t(id, email);
SELECT id, CASE WHEN 'analyst' = 'privacy_officer' THEN email ELSE regexp_replace(email, '^(.).*@', '\1***@') END AS email FROM customers;
```

**Result:** 1, a***@example.com for the analyst role

**Databricks SQL: row filter function**

```text
CREATE FUNCTION store_filter(store STRING)
RETURN is_account_group_member('admins') OR EXISTS (SELECT 1 FROM user_stores WHERE usr = current_user() AND user_stores.store = store);
ALTER TABLE sales SET ROW FILTER store_filter ON (store);
```

## Common Pitfalls

- Policies on the table but raw files readable
- Aggregations or exports that reveal hidden rows
- No test of what each role really sees
- Complex policies that make queries slow

## Interview Questions

**1. How do you give each region its own data in one table?**

A row policy driven by a mapping table of users or groups to regions.

**2. Column-level security or masking?**

Column security removes access. Masking keeps the column usable for joins or counts while hiding values.

**3. How can row security be bypassed?**

Direct storage access, copies without policies, or other engines that do not enforce it.

## Interview Answers in Depth

**Each country manager should see only their country in a shared table. How?**

**Strong answer:** A row access policy on the table using a mapping table of groups to countries maintained by owners, the same policy on related tables, no direct storage access, tests per role in CI, and service principals owning the tables.

**Follow-up: what about performance?** The filter column is a clustering or partition column and the mapping table is small.

**Can masked data leak?**

**Strong answer:** Yes, through filters, aggregates over small groups, joins with unprotected tables, copies and other engines. Masking reduces exposure but needs complete design.

**Trap:** protecting the warehouse while files are readable in storage.

**Views or policies?**

**Strong answer:** Policies attached to the table, because every access path is filtered consistently and logic exists once.

## Links

- Access Control: RBAC and ABAC
- Unity Catalog
