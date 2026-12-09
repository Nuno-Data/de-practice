# Networking for Data Engineers

## Summary

Azure data networking combines **virtual networks, network security groups, private endpoints, DNS and firewalls**. Most private connection failures are DNS failures.

## Key Concepts

| Feature | Purpose |
|---|---|
| VNet and subnet | Private address space |
| Network security group | Stateful allow and deny rules by priority |
| Private endpoint | Private IP for one service instance |
| Service endpoint | Subnet identity on the public service address |
| Private DNS zone | Resolves the service name to the private IP |
| NAT Gateway | Controlled outbound access |
| VNet peering | Connects networks, not transitive |
| ExpressRoute and VPN | Connection to on premises |

- A private endpoint is not enough: also disable public access
- Managed virtual networks exist inside Data Factory, Synapse and Fabric

## Deep Dive

**Follow one connection**

A Databricks job reads abfss://raw@stlake.dfs.core.windows.net. Steps: resolve the name, get a route to the address, pass the NSG and firewall, build TLS, present a token, pass the storage firewall, pass RBAC or ACL. Debug in this order. Each step has its own error: name not resolved, timeout, certificate, 401, 403.

**Why private DNS matters**

With a private endpoint, the public name becomes an alias to stlake.privatelink.dfs.core.windows.net. If your network is linked to the private DNS zone, it resolves to 10.x. If not, it resolves to the public address and the connection is refused, as public access is disabled. The certificate stays valid because the client still uses the original name. Never use the private IP in the connection string.

**One endpoint for each sub-resource**

ADLS needs dfs, and many tools also call blob. Create both. Synapse and Databricks have their own sub-resources. Missing the blob endpoint gives a job that can list files but fails elsewhere.

**Private endpoint or service endpoint**

Service endpoint: free, traffic stays on the Azure network, but the address is public, it works only from that subnet and is not reachable from on premises. Private endpoint: cost per hour and per GB, works over peering, VPN and ExpressRoute, and limits to one account. For regulated data choose private endpoint.

**Hub and spoke**

Hub has firewall, VPN or ExpressRoute, DNS resolver. Spokes hold workloads. Peering is not transitive, so spoke to spoke goes by the firewall with user-defined routes. A default route to the firewall may break services that need direct paths. Databricks and others publish the required addresses.

**NSG details**

Rules are ordered by priority number, lowest first, and stateful. Default rules allow traffic inside the virtual network and block inbound from the internet. Service tags such as Storage.WestEurope replace address lists. NSG rules do not affect what a user may do inside storage.

**Outbound and exfiltration**

A private lake does not stop a job from sending data elsewhere. Control outbound with a firewall allowing named destinations, managed virtual network with approved private endpoints, and tenant restrictions. Data exfiltration protection is a question in banks.

**Integration runtimes and gateways**

Data Factory has a managed virtual network with managed private endpoints that the owner of the target must approve. A pending approval looks like a timeout. For on premises: self-hosted runtime with outbound HTTPS only. At least two nodes. Fabric has the on-premises data gateway and managed private endpoints.

**Addresses**

Azure reserves five addresses in each subnet. Databricks with VNet injection uses two dedicated subnets. Azure Databricks subnets cannot easily grow later, so plan for maximum nodes. Overlapping ranges cannot be peered, and company mergers make this a real problem.

**Cost**

Private endpoint processing, cross-zone and cross-region traffic, NAT and firewall per GB. A central firewall inspecting 20 TB each day of storage traffic is expensive and slow. Put the private endpoint in the spoke for heavy flows.

**What DNS returns decides the path**

```python
import ipaddress

def path(resolved_ip, public_access):
    if ipaddress.ip_address(resolved_ip).is_private:
        return "private endpoint"
    return "public" if public_access else "refused"

print(path("10.0.4.5", False), path("20.60.1.1", False), sep=" | ")
```

**Output:** private endpoint | refused. The second job has no link to the private DNS zone.

**Largest cluster for a subnet**

```python
from ipaddress import ip_network

for size in (26, 25, 24):
    print(size, ip_network(f"10.2.0.0/{size}").num_addresses - 5)
```

**Output:** 26 59, 25 123, 24 251 nodes at most, shared by all clusters of the workspace

## AWS and GCP

| Need | Azure | AWS | GCP |
|---|---|---|---|
| Network | VNet (regional) | VPC (regional) | VPC (global) |
| Filtering | NSG | Security group and NACL | Firewall rules |
| Private service | Private endpoint | Interface endpoint | Private Service Connect |
| Dedicated line | ExpressRoute | Direct Connect | Cloud Interconnect |

## Examples

**Python: overlapping ranges block peering**

```python
from ipaddress import ip_network

hub = ip_network("10.0.0.0/16")
spokes = ["10.0.128.0/20", "10.1.0.0/16", "10.2.0.0/16"]
print([s for s in spokes if hub.overlaps(ip_network(s))])
```

**Output:** ['10.0.128.0/20']

**Python: usable addresses in a subnet**

```python
from ipaddress import ip_network

for size in (26, 24):
    print(size, ip_network(f"10.0.0.0/{size}").num_addresses - 5)
```

**Output:** 26 59, 24 251. Azure keeps five addresses in each subnet.

**Python: NSG rules by priority (simulation)**

```python
rules = [(200, "allow", 5432), (100, "deny", 5432), (300, "allow", 443)]

def decide(port):
    for priority, action, rule_port in sorted(rules):
        if rule_port == port:
            return action
    return "default rules"

print(decide(5432), decide(443))
```

**Output:** deny allow. The lowest number is checked first.

**Azure CLI: private endpoints and name resolution**

```text
az network private-endpoint list --query "[].{name:name, rg:resourceGroup}" -o table
nslookup stlakedev.dfs.core.windows.net
```

## Common Pitfalls

- A private endpoint without the matching private DNS zone
- Only one endpoint for a lake: blob and dfs are separate
- Leaving the public endpoint open
- A Databricks subnet too small to scale

## Interview Questions

**1. Private endpoint or service endpoint?**

A private endpoint gives the service a private IP in your network. A service endpoint keeps the public address but identifies your subnet.

**2. Connection fails from a private network. What first?**

Name resolution: does the name give the private IP from where the job runs?

**3. Is peering transitive?**

No. Spokes reach each other only with peering, or routing through a hub device.

## Interview Answers in Depth

**A job cannot reach storage after private endpoints were introduced. What do you check?**

**Strong answer:** Name resolution from the job's network. Then the zone link, both blob and dfs endpoints, approval state, routes and NSG, and last identity. The usual cause is DNS.

**Trap:** opening public access "for a test" and leaving it.

**How do you stop data from leaving the platform?**

**Strong answer:** Private endpoints in, controlled outbound by firewall or managed network, no shared keys, short SAS or none, label and log monitoring, and least privilege. Network alone is not enough because an authorized user can still copy.

**Service endpoint or private endpoint?**

**Strong answer:** Private for access over peering or from on premises and for isolation of one instance. Service endpoint is free and simple for Azure-only traffic with less strict needs.

## Links

- Networking for Data Engineers
- SSH and Networking Commands
