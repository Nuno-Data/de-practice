# Azure Databricks

## Summary

Azure Databricks is Databricks as a **first-party Azure service**, integrated with Entra ID, ADLS, Key Vault, private networking and Azure billing.

## Key Concepts

| Item | Azure detail |
|---|---|
| Workspace | An Azure resource with a managed resource group |
| Access connector | Managed identity for Unity Catalog storage |
| Storage credential and external location | Govern ADLS paths |
| VNet injection | Clusters in your network |
| Serverless | Compute in the Databricks account |
| Secret scope | Databricks or Key Vault backed |
| Unity Catalog | Central governance for an account and region |

- The Standard tier: no new workspaces after 1 April 2026, and remaining ones were announced to become Premium on 1 October 2026
- Bills have two parts: DBU and Azure virtual machines. Serverless includes the compute

## Deep Dive

**What "first-party" means**

You create the workspace as an Azure resource, pay on the Azure bill, sign in with Entra ID and get support from Microsoft. The engine and product are the same as on other clouds, with some feature timing differences. The user skills on the Databricks pages apply. This page is about the Azure parts.

**Two planes**

The control plane runs in the Databricks account: web application, jobs service, notebooks metadata. Classic compute runs as virtual machines in your subscription, in the managed resource group, in your network with VNet injection. Serverless compute runs in the Databricks side and reaches your data by network policies and private links. So the network team must treat serverless differently: private endpoints in your VNet are not used by it automatically.

**Storage access chain**

Access connector (managed identity) has Storage Blob Data Contributor on the lake. Unity Catalog storage credential points at the connector. External location joins path and credential. Catalog and schema have managed locations. Users get SELECT on tables and no Azure role at all on storage. If they also have a storage role, they avoid Unity Catalog. Remove it.

**Old way, and why it is wrong now**

DBFS mounts with keys or service principals gave every workspace user the same access. Passthrough is gone. If you see /mnt/ in a project, plan a migration: external locations, volumes for files, managed tables, and group grants.

**Identity**

Users and groups are synchronized from Entra ID at account level. Service principals run production jobs and own objects, never a person. Entra ID tokens or OAuth replace personal access tokens. For CI use federation from GitHub or Azure DevOps.

**Network design**

VNet injection with two dedicated subnets, no public IP on nodes, NAT or firewall for outbound. Front-end private link for users, back-end private link for nodes to control plane. Storage private endpoints for dfs and blob. Subnet size sets the node maximum. Forgotten firewall rules appear as clusters stuck at start.

**Cost on Azure**

DBU depends on workload type: jobs compute is much cheaper than all-purpose. VM price depends on size, region, and spot or reservation. Spot for workers, never for the driver. Photon has a higher DBU rate and pays off if the runtime falls enough. Also disks, public IPs, network, storage transactions, and logs. Budget policies and tags pass to system tables billing. VM reservations and Databricks commit plans reduce prices.

**Unity Catalog and regions**

One metastore in a region, shared by its workspaces. Catalogs by environment and domain. Bind production catalogs to production workspaces, so a development notebook cannot read them even when the user has grants. Data across regions: Delta Sharing.

**Tier changes**

Standard tier was announced to end on 1 October 2026, so access control features are there for all, but they may start disabled in upgraded workspaces. Check admin settings after the upgrade.

**With Fabric and Power BI**

Fabric can read Unity Catalog tables by mirroring the catalog, or shortcuts to ADLS. Power BI connects to SQL warehouses. Check how permissions carry over: Unity Catalog rules are not automatically enforced for files read by another engine.

**Disaster recovery**

Second workspace in another region from code, replicated data by deep clone or storage replication, catalog definitions and grants in Terraform, failover of jobs tested. Geo-redundant storage alone does not give consistent Delta tables at all times.

**Jobs or all-purpose**

```python
dbus, rate_job, rate_all = 1000, 0.30, 0.55
print(dbus * rate_job, dbus * rate_all, round((1 - rate_job / rate_all) * 100))
```

**Output:** 300.0 550.0 45. With invented rates 45 percent less for the same work.

**When Photon pays**

```python
base_hours, vm, dbu = 10, 4.0, 3.0
photon_dbu = dbu * 2
base = base_hours * (vm + dbu)
for speedup in (1.2, 1.5, 2.0):
    print(speedup, round(base_hours / speedup * (vm + photon_dbu), 1), base)
```

**Output:** 1.2 83.3 70.0, 1.5 66.7 70.0, 2.0 50.0 70.0. Below a speedup of about 1.43 it costs more in this example.

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| Identity to storage | Access connector | IAM role | Service account |
| Network | VNet injection | Customer VPC | Customer VPC |
| Sold as | Azure first-party service | Marketplace or direct | Marketplace or direct |

## Examples

**Python: two-part cost**

```python
nodes, hours = 5, 3
dbu_per_node, price_dbu, price_vm = 1.5, 0.30, 0.40
dbu = nodes * hours * dbu_per_node * price_dbu
vm = nodes * hours * price_vm
print(dbu, vm, dbu + vm)
```

**Output:** 6.75 6.0 12.75 with invented prices

**Python: addresses needed with VNet injection**

```python
from ipaddress import ip_network

usable = ip_network("10.1.0.0/25").num_addresses - 5
print(usable, usable >= 100, usable >= 150)
```

**Output:** 123 True False. Each node uses an address in both subnets.

**SQL: grants follow the hierarchy (simulation)**

```sql
CREATE TABLE grants AS SELECT * FROM (VALUES ('analysts', 'USE CATALOG', 'prod'), ('analysts', 'USE SCHEMA', 'prod.gold'), ('analysts', 'SELECT', 'prod.gold.sales'), ('interns', 'SELECT', 'prod.gold.sales')) AS t(who, privilege, object);
SELECT who FROM grants GROUP BY who HAVING COUNT(DISTINCT privilege) = 3;
```

**Result:** analysts. SELECT alone is not enough.

**SQL on Databricks: govern a path**

```text
CREATE EXTERNAL LOCATION raw_lake
  URL 'abfss://raw@stlakeprod.dfs.core.windows.net/'
  WITH (STORAGE CREDENTIAL lake_identity);
GRANT READ FILES ON EXTERNAL LOCATION raw_lake TO `data-engineers`;
```

## Common Pitfalls

- Mounts with account keys instead of Unity Catalog
- Subnets too small for autoscaling
- All-purpose clusters for scheduled jobs
- Direct storage access beside governed access

## Interview Questions

**1. How does Databricks read ADLS securely?**

An access connector's managed identity has a data role on storage. Unity Catalog wraps it as credential and external location.

**2. Azure Databricks or Fabric?**

Databricks for code-first engineering and multi-cloud. Fabric for Power BI-centered organizations and SaaS simplicity. Both read Delta.

**3. Why does a job wait for a cluster?**

Virtual machine start, quota, capacity or addresses. Serverless or pools reduce it.

## Interview Answers in Depth

**Secure a production Azure Databricks workspace.**

**Strong answer:** VNet injection, no public IP, private link, storage private endpoints. Unity Catalog with access connector, no direct storage roles, catalogs bound to workspaces. Entra groups, service principals for jobs, cluster policies, Key Vault secrets, audit system tables and diagnostic logs, all in Terraform.

**Follow-up: does serverless use your private endpoints?** Not automatically. It needs its own network configuration.

**Fabric or Databricks on Azure?**

**Strong answer:** I compare skills, Power BI dependence, multi-cloud, governance, workload and cost in a pilot. Both use Delta, so they can work together.

**Trap:** choosing by fashion.

**A cluster does not start. What do you check?**

**Strong answer:** Event log for the reason: VM quota, capacity in region, subnet addresses, outbound route to control plane or artifact storage, policy, or an init script. Then fix that one.

## Links

- Platform Architecture
- Unity Catalog
