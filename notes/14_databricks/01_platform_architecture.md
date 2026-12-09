# Platform Architecture

## Summary

Databricks combines managed compute, lakehouse tables, governance and developer tools. Learn the difference between the **control plane, compute plane, storage and catalog**.

## Key Concepts

| Part | Responsibility |
|---|---|
| Control plane | Manages workspaces, jobs and metadata services |
| Compute plane | Runs data processing |
| Storage | Holds table and file data |
| Unity Catalog | Governs data and AI assets |
| Workspace | Collaborative environment |

- Serverless compute is operated by Databricks
- Classic compute runs in the customer's cloud account
- Exact networking and storage depend on cloud and setup

## Deep Dive

**Draw this picture in an interview**

Left: users, notebooks, BI and jobs. Middle: the control plane, run by Databricks, with the web application, job scheduler, cluster manager, notebook storage and Unity Catalog. Right: the compute plane, where Spark works, either classic virtual machines in your cloud account or serverless machines in Databricks' account. Below: object storage in your account with the data. Then explain which arrow carries data and which only commands. That one picture answers most architecture and security questions.

**What happens when you run a cell**

The notebook sends the command to the control plane. It forwards it to the driver of your compute. The driver asks Unity Catalog: may this user read this table, and where is it? The catalog returns the location and short-lived credentials for that path. Executors read Parquet files from storage, compute, and the result goes back. The data itself does not pass through the control plane, but displayed results and notebook text may be stored there. Security reviewers care about this difference.

**Classic and serverless**

Classic: your account, your network, start in several minutes, you choose machine types, you pay the cloud for machines and Databricks for DBUs. Serverless: start in seconds, no machine choice, one price that includes the machines, network connections configured through policies and private endpoints. Classic gives control over libraries, instance types, and special hardware. Serverless removes idle and tuning. Serverless has limits on Spark APIs and configuration, so test before promising.

**The bill has two sides**

In classic compute you get a Databricks invoice (DBUs) and a cloud invoice (machines, disks, network, storage). A team that looks only at DBUs sees perhaps half. The example calculates it with illustrative prices.

**DBU**

A unit of processing capacity per hour. The price per DBU depends on the product: jobs compute is cheaper than all-purpose compute, SQL serverless differs, and the edition and cloud change it. The same notebook on all-purpose rather than job compute can cost two to three times as much. That is the easiest saving in many companies.

**Metastore, workspace, account**

The account contains workspaces and, per region, one Unity Catalog metastore. Workspaces attach to it. So tables are shared between workspaces of the region under one set of permissions, and workspaces separate people, networks and environments. Older workspaces used a Hive metastore per workspace, and migration from it is a common project.

**Why the lakehouse claim works**

Open files in your storage, transactions from Delta or Iceberg, permissions and lineage from Unity Catalog, engines for SQL, Spark, streaming and ML on the same tables. What is proprietary: Photon, the optimizer features, jobs, pipelines, and parts of the catalog. Say both sides.

**High availability and recovery**

The data is in object storage with its durability. The control plane is regional. For disaster recovery you need a second region: replicated tables (deep clone or sharing), the same workspace created with Terraform, jobs deployed by bundles, and permissions as code. If workspaces were clicked together, they cannot be rebuilt quickly. Test it.

**When not to choose it**

Small data with only SQL, a team without Spark knowledge, strict requirement for no external control plane, or a cloud-native stack that already works. An honest "not here" increases credibility.

**Two invoices**

```python
def hourly(nodes, dbu_per_node, dbu_price, vm_price):
    databricks = nodes * dbu_per_node * dbu_price
    cloud = nodes * vm_price
    return round(databricks, 2), round(cloud, 2), round(databricks + cloud, 2)

print(hourly(5, 2, 0.15, 0.40), hourly(5, 2, 0.55, 0.40))
```

**Output:** (1.5, 2.0, 3.5) (5.5, 2.0, 7.5). The same machines as job compute and as all-purpose compute, with illustrative prices.

**Who needs which path?**

```python
paths = {"command": ["user", "control plane", "driver"], "table bytes": ["storage", "executors"], "displayed result": ["driver", "control plane", "user"]}
print([name for name, path in paths.items() if "control plane" in path])
```

**Output:** ['command', 'displayed result']

## AWS and GCP

| Part | Databricks on AWS | Databricks on GCP |
|---|---|---|
| Storage | S3 | Cloud Storage |
| Identity | Databricks identities and IAM setup | Databricks identities and Google Cloud setup |
| Native alternatives | EMR, Glue, Athena, Redshift | Managed Service for Apache Spark, BigQuery |

## Examples

**Python: separate the responsibilities**

```python
services = {
    "control": ["workspace", "job scheduling"],
    "compute": ["spark", "sql warehouse"],
    "storage": ["delta files"],
    "governance": ["unity catalog"],
}
print(next(name for name, parts in services.items() if "spark" in parts))
```

**Output:** compute

**Python: trace a query**

```python
steps = ["authenticate", "check permissions", "plan", "read allowed files", "return result"]
print(" -> ".join(steps))
```

**Output:** the five steps in order

**SQL: inspect the current context on Databricks**

```text
SELECT current_catalog(), current_schema(), current_user();
```

## Common Pitfalls

- Mixing control and compute responsibilities
- Assuming serverless and classic networking are identical
- Giving users direct storage access that bypasses governance

## Interview Questions

**1. What is the control plane?**

The services that manage the platform and coordinate work.

**2. Serverless or classic compute?**

Databricks operates serverless compute. Classic compute uses resources in the customer's cloud account.

**3. Where is the data?**

In configured cloud storage, with access governed through platform controls.

## Interview Answers in Depth

**Explain the Databricks architecture.**

**Strong answer:** A control plane run by Databricks manages the interface, jobs and catalog. Compute runs in my cloud account (classic) or in Databricks' account (serverless). Data stays in object storage, and Unity Catalog gives permission and short-lived credentials. Table data flows between storage and executors, while results shown to the user pass through the control plane.

**Follow-up: what would a security team ask?** Where data and results travel, network path, keys, identity, audit logs and who can reach storage directly.

**Classic or serverless compute?**

**Strong answer:** Serverless for quick start, variable load and less operation. Classic for special libraries, hardware, network control or unsupported APIs. I compare full cost, since classic includes machines and idle time.

**Trap:** comparing DBU prices only.

**How would you recover from the loss of a region?**

**Strong answer:** Replicated critical tables, infrastructure and jobs as code, permissions as code, a defined data loss and recovery time, and a practised failover including upstream sources.

## Links

- Lake vs Warehouse vs Lakehouse
- Architecture: Driver, Executors, Cluster Manager
