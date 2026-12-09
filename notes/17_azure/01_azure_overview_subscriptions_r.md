# Azure Overview: Subscriptions, Resource Groups, Billing

## Summary

Azure organizes work as **tenant, management groups, subscriptions, resource groups and resources**. Permissions and policies set at a higher level are inherited by everything below.

## Key Concepts

| Level | Purpose |
|---|---|
| Tenant | One Microsoft Entra directory of identities |
| Management group | Groups subscriptions for policy and access |
| Subscription | Billing, quota and access boundary |
| Resource group | Container of resources with one lifecycle |
| Resource | One service instance, such as a storage account |

- Azure Policy controls which configurations are allowed. RBAC controls who may act
- Tags are not inherited by default. A policy can copy or require them
- Budgets alert and can start automation, but do not stop spending by themselves
- Region pairs and availability zones are different protections

## Deep Dive

**Why there are so many levels**

Each level answers a different question. Tenant: who are our people? Management group: which rules apply to many subscriptions? Subscription: who pays, which quotas, how big is the damage of a mistake? Resource group: what is created and deleted together? If you can say the question of each level, you do not need to memorize a list.

**Inheritance is the important mechanism**

Role assignments and policies flow down and add up. A Contributor at the management group is Contributor everywhere below, and you cannot remove it lower. RBAC is additive: the result is the union of all assignments, apart from deny assignments, which Azure itself creates in special cases. So give strong roles low and weak roles high. An interviewer may ask how to block an Owner from one resource group. You cannot by a lower role, you move the assignment.

**Landing zone**

A common design: platform subscriptions for identity, network hub and logs, and landing zone subscriptions for each domain and environment. Data platform production and development are separate subscriptions, because quota, cost and permissions are then separate. Management group policies require allowed regions, tags, diagnostic settings and no public network access.

**Policy effects**

Audit reports, Deny blocks, Modify changes tags, DeployIfNotExists adds missing configuration such as diagnostics. Start with Audit for some weeks, fix existing resources, and then Deny. Deny on the first day breaks deployments of other teams. This order is a good sign of experience.

**Resource group practice**

Group by lifecycle and not by type. A storage account with production data should not share a group with a cluster that is recreated weekly, because deleting the group removes the data too. Resource locks (CanNotDelete) protect. A lock works on the control plane: it does not stop someone from deleting blobs inside.

**Resource providers and quotas**

A new subscription may not have a provider registered, and VM quotas are per region and VM family. A Spark job that suddenly cannot start twenty nodes often hits quota. Ask for quota before a launch, not during it.

**Regions and zones**

Zone-redundant services survive the loss of a datacenter group. Zonal resources are pinned to one zone. Cross-region replication protects from regional loss but is usually asynchronous, so some data can be lost. Not every region has zones or every service. Check the region before you promise an architecture.

**Cost**

Cost analysis by subscription, group, tag and meter. Exports write daily files to storage for your own reports. Reservations and savings plans lower the price of stable compute. The usual waste in data platforms: dedicated SQL pools and clusters left running, Fabric capacity not paused, Log Analytics ingestion, zone-redundant storage for temporary data, egress between regions, old snapshots.

**Infrastructure as code**

Bicep is the native language, Terraform the multi-cloud choice. Both call Azure Resource Manager. Run what-if or plan in the pull request and deploy with a federated identity. Bicep has no state file, the platform is the state. Terraform has one and must protect it.

**Cost of a pool that nobody stops**

```python
price_hour, used_hours, days = 12, 9, 22
always_on = price_hour * 24 * 30
scheduled = price_hour * used_hours * days
print(always_on, scheduled, round((1 - scheduled / always_on) * 100))
```

**Output:** 8640 2376 72. Illustrative price: 72 percent less by pausing outside working hours.

**Roles add up and cannot be reduced below**

```python
assignments = [("/mg", "ana", "Contributor"), ("/mg/sub/rg", "ana", "Reader")]

def roles(user, scope):
    return {r for s, u, r in assignments if u == user and (scope == s or scope.startswith(s + "/"))}

print(sorted(roles("ana", "/mg/sub/rg")))
```

**Output:** ['Contributor', 'Reader']. The lower Reader does not remove Contributor.

## AWS and GCP

| Concept | Azure | AWS | GCP |
|---|---|---|---|
| Main boundary | Subscription | Account | Project |
| Grouping | Management group | Organizational unit | Folder |
| Lifecycle container | Resource group | CloudFormation stack (nearest) | Project (nearest) |
| Guardrail | Azure Policy | SCP and Config rules | Organization policy |

## Examples

**Python: inherited role assignments (simulation)**

```python
scope = "/mg-data/sub-prod/rg-lake/stlake"
grants = {"/mg-data": {"Reader"}, "/mg-data/sub-prod/rg-lake": {"Contributor"}, "/mg-data/sub-dev": {"Owner"}}
effective = set()
for level, roles in grants.items():
    if scope == level or scope.startswith(level + "/"):
        effective |= roles
print(sorted(effective))
```

**Output:** ['Contributor', 'Reader']

**SQL: cost with missing tags**

```sql
CREATE TABLE costs AS SELECT * FROM (VALUES ('rg-lake', 'sales', 120), ('rg-dw', 'sales', 300), ('rg-test', NULL, 80)) AS t(rg, team, cost);
SELECT COALESCE(team, 'untagged') AS team, SUM(cost) AS cost FROM costs GROUP BY 1 ORDER BY 2 DESC;
```

**Result:** sales 420, untagged 80

**Python: policy check before deployment (simulation)**

```python
allowed = {"westeurope", "northeurope"}
resources = {"stlake": "westeurope", "dbw": "northeurope", "evh": "eastus"}
print([name for name, region in resources.items() if region not in allowed])
```

**Output:** ['evh']

**Azure CLI: confirm where you work**

```text
az account show --query "{subscription:name, tenant:tenantId}"
az group list --query "[].{name:name, location:location}" -o table
```

## Common Pitfalls

- Running commands in the wrong subscription
- Putting resources with different lifecycles in one resource group
- Giving Owner on a subscription when one resource is enough
- Deleting a resource group without listing what is inside

## Interview Questions

**1. Subscription or resource group?**

A subscription is a billing, quota and access boundary. A resource group collects resources that live and die together.

**2. Azure Policy or RBAC?**

Policy evaluates the configuration of resources. RBAC decides what an identity may do.

**3. How do you attribute cost?**

Subscriptions and resource groups by domain, required tags, cost exports and an owner for each.

## Interview Answers in Depth

**How would you organize Azure for a data platform?**

**Strong answer:** One tenant. Management groups for platform and workloads with policies for region, tags, network and diagnostics. Separate production and development subscriptions by domain. Resource groups by lifecycle, access by Entra groups, everything deployed by code with federated identity.

**Follow-up: why not one subscription?** Quotas, cost and mistakes would be shared, and permission at subscription level would be dangerous.

**A user still has write access after you gave Reader. Why?**

**Strong answer:** Roles are additive and inherited. Another assignment, from a parent scope or group, gives write. I check effective access and remove that source.

**Trap:** believing the most specific assignment wins.

**What protects a production storage account from deletion?**

**Strong answer:** A delete lock, few Owners with PIM, its own resource group, soft delete and versioning for data, and a tested restore. The lock does not protect the blobs.

## Links

- Cloud Cost Basics and FinOps
- AWS Overview: Accounts, Regions, Billing
