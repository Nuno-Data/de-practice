# Networking for Data Engineers

## Summary

Data networking determines **which services can connect, through which path and with what protection**. IAM and network access both matter.

## Key Concepts

| Feature | Purpose |
|---|---|
| VPC | Virtual network |
| Subnet | Regional IP range |
| Firewall rule | Allow or deny traffic |
| Private Google Access | Reach Google APIs from eligible private resources |
| Private Service Connect | Private service endpoints |
| Cloud NAT | Outbound internet without external IP |
| VPC Service Controls | Service perimeter against some data-exfiltration risks |

- DNS can select public or private endpoints
- A private IP does not replace authentication

## Deep Dive

**You need enough to diagnose**

Most data engineers do not design networks, and lose days with "connection timed out". Learn the path: name resolution, route, firewall, service listening, TLS, authentication, authorization. Test in this order. Timeout usually means network or firewall. Connection refused means it arrived and nobody listens. 401 or 403 means the network is fine. This classification alone impresses.

**Google VPC differences**

The network is global, subnets regional, firewall rules belong to the network and match by tags or service accounts. Two VMs in different regions of one VPC talk over private addresses. Routes are implicit between subnets.

**Reaching Google APIs privately**

BigQuery and Cloud Storage are APIs, not machines in your VPC. A VM without external IP needs Private Google Access on the subnet, or Private Service Connect for Google APIs. Without it, a Spark cluster without external IPs cannot read Cloud Storage and hangs. This is the most frequent real failure.

**Reaching managed databases**

Cloud SQL with private IP uses a peering to Google's network (private services access) or Private Service Connect. Peering is not transitive: if A peers with B and B with C, A does not reach C. So an on-premises network connected to your VPC may not reach a database in the peered network without extra configuration. A classic interview trap.

**Address planning**

Peered or connected networks may not overlap. 10.0.0.0/16 in all projects makes future connection impossible. Reserve ranges per environment, leave space for GKE pods, Dataflow workers and service ranges. A /28 for a cluster that needs 40 workers fails at peak. Calculate.

**Outbound**

Workers without external IP reach the internet through Cloud NAT, with logs and fixed addresses that a partner can allow. Ports per VM limit the number of simultaneous connections to one destination: a scraping job with thousands of connections fails at random.

**VPC Service Controls**

IAM answers who. A perimeter answers from where and to where. A stolen credential with valid IAM cannot copy data from a project in the perimeter to one outside. It also blocks legitimate jobs, so begin in dry-run mode, read violations for weeks, add ingress and egress rules, then enforce. Being able to say "dry run first" is valued.

**Hybrid connection**

VPN: quick, over the internet, limited bandwidth per tunnel. Interconnect: private line, high bandwidth, weeks to set up. Calculate: 50 TB over 1 Gbit/s at 70 percent takes about 6.6 days. Then a transfer appliance or more bandwidth might be better.

**Serverless and VPC**

Cloud Run reaches private addresses by direct VPC egress or a connector. Connectors have throughput limits. Cloud Run functions is the same base.

**Same region matters**

Latency within a region is below a few milliseconds. Between continents about 100 to 200. A pipeline making 10,000 sequential calls of 150 ms needs 25 minutes only for waiting. Batch and place nearby.

**Transfer time**

```python
def days(tb, gbit_s, efficiency=0.7):
    return round(tb * 8e12 / (gbit_s * 1e9 * efficiency) / 86_400, 1)

print(days(50, 1), days(50, 10))
```

**Output:** 6.6 0.7

**Do networks overlap, and is the subnet large enough?**

```python
import ipaddress as ip

a, b = ip.ip_network("10.0.0.0/16"), ip.ip_network("10.0.128.0/20")
subnet = ip.ip_network("10.1.0.0/28")
print(a.overlaps(b), subnet.num_addresses - 4, subnet.num_addresses - 4 >= 40)
```

**Output:** True 12 False. Google reserves four addresses in each primary subnet range.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Network | VPC | VPC |
| Private service access | PrivateLink | Private Service Connect |
| NAT | NAT Gateway | Cloud NAT |
| API private path | VPC endpoints | Private Google Access and service options |

## Examples

**Python: check address ranges**

```python
from ipaddress import ip_network

print(ip_network("10.0.0.0/20").overlaps(ip_network("10.0.8.0/24")))
print(ip_network("10.0.0.0/20").overlaps(ip_network("10.1.0.0/24")))
```

**Output:** True, then False

**Python: troubleshoot in order**

```python
checks = [("dns", True), ("route", True), ("firewall", False), ("tls", None), ("iam", None)]
print(next(name for name, passed in checks if passed is False))
```

**Output:** firewall

**Python: choose allowed traffic (simulation)**

```python
rules = [{"source": "10.0.1.0/24", "port": 5432, "allow": True}]

def allowed(source, port):
    return any(rule["source"] == source and rule["port"] == port and rule["allow"] for rule in rules)

print(allowed("10.0.1.0/24", 5432), allowed("0.0.0.0/0", 5432))
```

**Output:** True False

**gcloud: inspect networks**

```text
gcloud compute networks list
gcloud compute firewall-rules list --format="table(name,network,direction,sourceRanges.list())"
```

## Common Pitfalls

- Opening a database to every address
- Diagnosing IAM before DNS and routes
- Overlapping private ranges

## Interview Questions

**1. IAM or firewall?**

IAM authorizes service actions. A firewall controls network traffic.

**2. Why use private access?**

To avoid unnecessary public paths.

**3. How do you diagnose connectivity?**

Check name resolution, routes, filtering, endpoint, TLS, identity and service permissions.

## Interview Answers in Depth

**A Spark job without external IPs cannot read Cloud Storage. What do you check?**

**Strong answer:** Private Google Access on the subnet, routes and DNS for Google APIs, egress firewall, service account permission and perimeter. Timeout points to the network, 403 to permission.

**Trap:** giving the machines public addresses as the solution.

**What do VPC Service Controls add to IAM?**

**Strong answer:** A boundary that limits data movement by context, so valid credentials outside or copying to an external project are refused. I start in dry run, define exceptions and then enforce.

**Follow-up: do they replace IAM?** No, both must allow.

**Cloud Run must reach a private database. How?**

**Strong answer:** VPC egress, private IP or Private Service Connect, firewall, a connection pool limited by instances times concurrency, and IAM database authentication or a secret.

## Links

- Encryption and Key Management
- SSH and Networking Commands
