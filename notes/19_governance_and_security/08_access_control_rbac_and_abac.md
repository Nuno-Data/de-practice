# Access Control: RBAC and ABAC

## Summary

Access control decides **who can do what on which data**. RBAC grants permissions through roles. ABAC decides from attributes of the user, the data and the context.

## Key Concepts

| Model | How it decides | Strength |
|---|---|---|
| RBAC | User is in role, role has permissions | Simple, auditable |
| ABAC | Rules on attributes such as department, classification, region | Scales with many datasets |
| ACL | List of users per object | Fine, hard to manage at scale |

- Least privilege: only what the task needs, for the time it needs
- Separate duties: the person who approves is not the person who uses
- Groups, not individuals, receive grants
- Review access regularly and remove what is unused

## Deep Dive

**The goal**

Give people the access they need quickly, and nothing more, with proof. The two failures are opposite: too open (everyone is admin, a breach exposes everything) and too slow (access takes weeks, people share credentials or copy data to spreadsheets). Good access design reduces both with self-service requests and automatic policy.

**RBAC in practice**

Define roles from job functions and data domains: sales_analyst_reader, finance_engineer_writer. Grant permissions to roles, roles to groups from the identity provider, people to groups. Never grant to individuals directly, because people change jobs and grants stay. Hierarchies: object privileges on catalogs, schemas, tables. Problem at scale: role explosion, such as reader per region per domain per sensitivity, hundreds of roles that nobody understands.

**ABAC in practice**

Policies use attributes: user department, clearance, location, data classification, domain, region, purpose, time. One policy such as "users may read data of their own region unless restricted" replaces dozens of roles. Implemented with tags: Lake Formation LF-Tags, IAM conditions on tags, BigQuery policy tags and IAM conditions, Unity Catalog attribute-based policies. Requirements: trustworthy attributes from HR and the catalog, and protection of who can change tags, because changing a tag changes access.

**Combining models**

Common pattern: RBAC for coarse access (who can use the warehouse, which domain), ABAC for fine rules (sensitive columns, regions), row and column policies in the engine. Document the decision path so auditors can follow it.

**Least privilege and time**

Standing access is risk. Just-in-time access grants elevated rights for hours with approval and logging, such as Privileged Identity Management or temporary role assumption. Production write access for engineers should be rare: deployments go through CI service identities. Read access to sensitive data expires and must be renewed with a reason.

**Service identities**

Pipelines need identities too. One identity per pipeline or job, scoped to its inputs and outputs, no shared super user. Workload identity instead of keys. Review service identity permissions as carefully as human ones, because they often have more access and less monitoring.

**Access requests**

Self-service request in the catalog, with purpose, approved by the owner or automatically for low-risk data, provisioned by group membership through automation, recorded, and expiring. Measure time to grant. A two-day self-service process beats a two-week ticket queue and reduces shadow copies.

**Reviews and recertification**

Quarterly: owners see who has access and confirm or remove. Use usage data: access unused for 90 days is removed automatically or flagged. Audits ask for evidence of these reviews.

**Separation of duties**

The person who approves access should not be the one receiving it. Developers who write pipeline code should not alone deploy to production. Admins of the platform should not be able to delete audit logs. Build these into tooling, not trust.

**Breaking the glass**

Emergency access exists for incidents, is strongly protected, alerts on use, and is reviewed afterwards.

**Role explosion versus one policy**

```python
regions, domains, levels = 6, 8, 3
print(regions * domains * levels, "roles with RBAC alone, or a single attribute policy")
```

**Output:** 144 roles with RBAC alone, or a single attribute policy

**Effective access across group paths**

```sql
CREATE TABLE user_groups AS SELECT * FROM (VALUES ('ana', 'analysts'), ('ana', 'project_x')) AS t(usr, grp);
CREATE TABLE group_grants AS SELECT * FROM (VALUES ('analysts', 'gold.sales'), ('project_x', 'silver.customers_raw')) AS t(grp, obj);
SELECT DISTINCT g.obj FROM user_groups u JOIN group_grants g USING (grp) WHERE u.usr = 'ana' ORDER BY 1;
```

**Result:** gold.sales and silver.customers_raw. A forgotten project group gives raw customer data.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| RBAC | IAM roles and policies | IAM roles |
| ABAC | Tags in IAM conditions, Lake Formation LF-Tags | IAM conditions, tags, policy tags |
| Data grants | Lake Formation, Redshift GRANT | BigQuery dataset and table IAM |

## Examples

**SQL: RBAC with roles in a warehouse (simulation)**

```sql
CREATE TABLE grants AS SELECT * FROM (VALUES ('analyst', 'gold.sales', 'SELECT'), ('engineer', 'silver.orders', 'MODIFY'), ('engineer', 'gold.sales', 'SELECT')) AS t(role, obj, priv);
CREATE TABLE members AS SELECT * FROM (VALUES ('ana', 'analyst'), ('rui', 'engineer')) AS t(usr, role);
SELECT m.usr, g.obj, g.priv FROM members m JOIN grants g USING (role) WHERE m.usr = 'ana';
```

**Result:** ana may SELECT gold.sales

**Python: ABAC decision**

```python
def allowed(user, data, action):
    if data["classification"] == "restricted" and not user.get("clearance"):
        return False
    return action == "read" and user["department"] in data["departments"]

data = {"classification": "confidential", "departments": {"sales", "finance"}}
print(allowed({"department": "sales"}, data, "read"), allowed({"department": "hr"}, data, "read"))
```

**Output:** True False

**Python: unused grants to remove**

```python
grants = {"ana": {"sales", "hr"}, "rui": {"orders"}}
used_90_days = {"ana": {"sales"}, "rui": {"orders"}}
print({u: sorted(g - used_90_days.get(u, set())) for u, g in grants.items() if g - used_90_days.get(u, set())})
```

**Output:** {'ana': ['hr']}

## Common Pitfalls

- Granting to individuals
- Roles that grow forever
- Shared service accounts with broad rights
- Access that is never reviewed

## Interview Questions

**1. RBAC or ABAC?**

RBAC is simple for stable roles. ABAC scales when many datasets and users differ by attributes. Many systems combine both.

**2. What is least privilege?**

Only the permissions needed for the task, for the needed time, and nothing more.

**3. How do you handle a temporary need?**

Time-limited access with approval, removed automatically.

## Interview Answers in Depth

**Design access control for a lakehouse used by 500 analysts in 10 domains.**

**Strong answer:** Identity from the company directory, groups by domain and function, RBAC for catalogs and schemas, tags for sensitivity and region with ABAC policies for masking and row filters, self-service requests approved by owners, expiring grants, service identities per pipeline, quarterly reviews with usage data, and audit logs.

**Follow-up: how do you stop people bypassing the policy?** No direct storage access for users, only through the governed engine.

**RBAC or ABAC?**

**Strong answer:** Both: RBAC for coarse, stable access, ABAC where many datasets and users vary by attributes like region and sensitivity, which avoids role explosion.

**Trap:** ignoring that attribute and tag changes must themselves be controlled.

**How do you remove unneeded access?**

**Strong answer:** Expiring grants, owner recertification, and automatic removal of access unused for a period.

## Links

- IAM Roles and Policies
- Row and Column-Level Security
