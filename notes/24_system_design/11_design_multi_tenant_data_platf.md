# Design: Multi-Tenant Data Platform

## Summary

Prompt: **design a platform serving many customers or internal teams** with isolation, fair resource use, per-tenant cost, and self-service. Key choices are the isolation model (shared tables, schema per tenant, or account per tenant), access control, quotas, and tenant-aware operations.

## Key Concepts

| Model | Isolation | Cost | Operations |
|---|---|---|---|
| Shared tables with tenant_id | Row-level security | Cheapest | One schema to change, noisy neighbours |
| Schema or dataset per tenant | Permissions per schema | Medium | Many objects, migrations per tenant |
| Account or project per tenant | Strongest | Highest | Automation required for everything |

**Platform features**

- Tenant ID in every table, event and log line
- Quotas and workload isolation (reservations, warehouses, queues per tenant tier)
- Cost attribution by labels or query tags
- Self-service onboarding through templates and infrastructure as code
- Data contracts per producing team (internal data mesh)

**Risks**

- Data leaking between tenants through a missing filter
- One large tenant slowing everyone
- Schema changes that must roll out to hundreds of tenants

## Deep Dive

**Two kinds of tenants**

External tenants: customers of a SaaS product who get analytics on their own data, often through embedded dashboards or exports. Internal tenants: business domains or teams sharing a company platform. Both need isolation, fair resource sharing and cost visibility, but external tenants raise the stakes: a leak between customers is a security incident with legal consequences.

**Isolation models**

Pooled: shared tables with a tenant_id column and row-level security; cheapest and easiest to evolve, but every access path must apply the filter and one tenant can affect others' performance. Bridge: schema or dataset per tenant within shared infrastructure; clearer permissions, easier per-tenant deletion and export, but schema changes must be applied to many copies. Silo: separate accounts, projects or databases per tenant; strongest isolation and customization, highest cost and automation needs. Many SaaS platforms use tiers: pooled for small tenants, silo for large or regulated ones.

**Enforcing isolation**

Tenant ID in every record, event and log; consumers access secure views or row access policies bound to their identity, never base tables; automated tests that query as tenant A and assert no rows from tenant B; encryption keys per tenant for silo tiers; audit logging per tenant. For embedded analytics, the application signs tokens that carry the tenant ID, and the BI layer applies row-level rules from the token.

**Resource fairness**

Noisy neighbours are the classic multi-tenant problem. Use workload management: separate warehouses, reservations or queues per tier, per-tenant query limits and timeouts, result caching, and pre-aggregated tables for dashboards. Large tenants may get dedicated compute billed accordingly.

**Partitioning and clustering by tenant**

Cluster or partition large tables by tenant_id (and date), so queries for one tenant read little data and deletion of a tenant's data is efficient. Watch skew: one tenant can be 100 times larger than others.

**Onboarding and change management**

Self-service onboarding with templates and infrastructure as code creates schemas, roles, service accounts, quotas and dashboards in minutes. Schema changes roll out progressively across tenants with versioned migrations and feature flags.

**Cost attribution**

Tag compute and storage by tenant where siloed; for pooled resources, attribute by query tags, bytes scanned or slot time per tenant. This feeds pricing tiers and identifies tenants whose usage needs optimization.

**Internal platforms and data mesh**

For internal domains, multi-tenancy looks like data mesh: domains own data products in their own spaces, a central platform provides self-service infrastructure, governance is federated with common standards (contracts, quality, catalog, security). The same isolation and cost questions apply.

**Compliance and deletion**

Know where each tenant's data lives, including backups, logs and derived tables. Support complete export and deletion when a customer leaves, within contractual time limits, and data residency per region if required.

**Automated isolation test**

```sql
CREATE TABLE sales AS SELECT * FROM (VALUES ('acme', 100), ('acme', 50), ('globex', 70)) AS t(tenant_id, amount);
CREATE MACRO tenant_sales(t) AS TABLE SELECT * FROM sales WHERE tenant_id = t;
SELECT COUNT(*) FILTER (WHERE tenant_id <> 'acme') AS leaked_rows, SUM(amount) AS acme_total FROM tenant_sales('acme');
```

**Result:** 0 leaked rows and a total of 150. A test like this runs in CI for every access path, for every tenant pair in a sample.

**Tier assignment by usage**

```python
usage_tb_month = {"acme": 2.5, "globex": 40.0, "initech": 0.3, "umbrella": 12.0}
def tier(tb):
    return "dedicated compute" if tb >= 10 else "shared pool"
print({t: tier(u) for t, u in usage_tb_month.items()})
```

**Output:** {'acme': 'shared pool', 'globex': 'dedicated compute', 'initech': 'shared pool', 'umbrella': 'dedicated compute'}. Heavy tenants move to dedicated compute so they cannot slow the shared pool.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Row-level isolation | Lake Formation row filters, Redshift RLS | BigQuery row-level access policies |
| Workload isolation | Redshift workgroups, EMR per tenant | BigQuery reservations and assignments |
| Account per tenant | AWS Organizations | Projects in folders |

## Examples

**SQL: row-level security by tenant**

```sql
CREATE TABLE events AS SELECT * FROM (VALUES ('acme', 1), ('acme', 2), ('globex', 3)) AS t(tenant_id, event_id);
SET VARIABLE current_tenant = 'acme';
CREATE VIEW my_events AS SELECT * FROM events WHERE tenant_id = getvariable('current_tenant');
SELECT COUNT(*) FROM my_events;
```

**Result:** 2. Consumers query the view, never the base table, so the tenant filter cannot be forgotten.

**Python: cost per tenant from query tags**

```python
queries = [("acme", 120), ("globex", 30), ("acme", 50), ("initech", 300)]
from collections import defaultdict
cost = defaultdict(int)
for tenant, gb in queries:
    cost[tenant] += gb
print(max(cost, key=cost.get), dict(cost))
```

**Output:** initech {'acme': 170, 'globex': 30, 'initech': 300}. One tenant scans the most: candidate for its own reservation or pricing tier.

## Common Pitfalls

- Relying on every query to remember WHERE tenant_id
- No per-tenant limits, so one tenant degrades all
- Manual onboarding that does not scale
- No way to delete one tenant's data completely

## Interview Questions

**1. Shared tables or schema per tenant?**

Shared tables with row-level security scale best and are cheapest; separate schemas or accounts give stronger isolation for regulated or large tenants. Often a mix by tier.

**2. How do you stop noisy neighbours?**

Quotas, separate compute pools or reservations for big tenants, and query limits.

**3. How do you delete a tenant's data?**

Tenant ID everywhere, partitioning or clustering by tenant, and a tested deletion process including backups and logs.

## Interview Answers in Depth

**Design analytics for a SaaS product where each customer sees only their data.**

**Strong answer:** Events and application data with tenant IDs flow into a lakehouse or warehouse; tables clustered by tenant and date; consumers query secure views with row-level policies bound to signed tokens carrying the tenant; pre-aggregated tables for embedded dashboards; tiers with shared pools for small tenants and dedicated compute or silos for large or regulated ones; automated isolation tests; per-tenant cost attribution, export and deletion.

**Follow-up: a large customer demands their own encryption key.** Offer a silo tier with customer-managed keys for their storage and compute.

**How do you roll out a schema change to 500 tenant schemas?**

**Strong answer:** Versioned migrations applied by automation in waves, backward-compatible changes first, monitoring, and the ability to pause.

**Trap:** trusting every analyst to add WHERE tenant_id manually.

**How would an internal data mesh relate to this?**

**Strong answer:** Domains are tenants owning data products on a shared self-service platform with federated governance.

## Links

- Row and Column-Level Security
- Data Architecture Patterns: Lambda, Kappa, Data Mesh
