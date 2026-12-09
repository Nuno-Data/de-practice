# Networking for Data Engineers

## Summary

AWS data networking combines **VPC paths, filtering, DNS, encryption and IAM**. Private connectivity does not replace authorization.

## Key Concepts

| Feature | Purpose |
|---|---|
| VPC and subnet | Private network and address range |
| Route table | Traffic path |
| Security group | Stateful resource filter |
| Network ACL | Stateless subnet filter |
| NAT Gateway | Outbound access from private subnets |
| VPC endpoint | Private service access |
| PrivateLink | Private service connections |

- Gateway endpoints exist for S3 and DynamoDB
- Endpoint and NAT costs depend on use

## Deep Dive

**Follow a packet**

Glue in a private subnet wants RDS in another subnet. DNS resolves the endpoint to a private IP. The route table has the local route. The outbound rule of Glue's security group permits 5432. RDS's security group permits inbound 5432 from Glue's group. NACLs allow both directions. The database listens, TLS and password follow. Testing in this order finds any fault. Timeout: route, group or NACL. Refused: not listening. Authentication error: the network is fine.

**Public and private subnet**

The only difference is the route: public has a route to an internet gateway. A resource also needs a public IP. Private subnets use NAT for outbound. Databases and Spark workers belong in private ones.

**Security group and NACL**

Group: stateful, attached to the resource, only allow rules, may refer to another group. NACL: stateless, on the subnet, allow and deny, so return traffic on high ports must be allowed. A custom NACL without ephemeral ports 1024 to 65535 gives timeouts that nobody understands. Refer to groups, not IP ranges.

**Glue needs to talk to itself**

A Glue connection in a VPC requires a security group with a self-referencing inbound rule for all TCP, since workers talk to each other. And if it needs S3, an endpoint or NAT. Very frequent error in practice and in interviews.

**Endpoints**

Gateway endpoints: S3 and DynamoDB, a route table entry, no hourly charge. Interface endpoints: a network interface with private IP per zone, charged per hour and GB, for Secrets Manager, Glue, KMS, STS, Kinesis and others. A private Glue job without internet needs several. Compute cost: 8 endpoints x 3 zones is more than 170 per month at 0.01 per hour: sometimes NAT is cheaper for small traffic.

**PrivateLink, peering, Transit Gateway**

Peering: two VPCs, not transitive, no overlapping addresses. Transit Gateway: a hub for many VPCs and on-premises, charged per attachment and GB. PrivateLink: expose one service, no network merging, overlapping addresses allowed. Choose PrivateLink to consume a vendor (Snowflake, Databricks), Transit Gateway for a company network.

**DNS**

Private hosted zones and endpoint private DNS decide which address a name resolves to. If a name resolves to a public IP inside a private subnet, traffic goes to NAT. Check by nslookup first.

**IP exhaustion**

Each Glue worker, EMR node, Lambda ENI and EKS pod needs addresses. A /24 gives 251. A job with 300 workers fails with a capacity message about IPs. Plan /20 or larger for data subnets.

**Cross-AZ**

Traffic between zones is charged and slightly slower. Put NAT per zone, readers near their brokers (follower fetching in Kafka).

**Hybrid**

Site-to-site VPN: quick, about 1.25 Gbit/s per tunnel. Direct Connect: steady and large, takes weeks. DataSync and Snow devices for bulk. Calculate days before choosing.

**Addresses for a big job**

```python
import ipaddress as ip

for cidr in ("10.0.1.0/24", "10.0.16.0/20"):
    usable = ip.ip_network(cidr).num_addresses - 5
    print(cidr, usable, usable >= 300)
```

**Output:** 10.0.1.0/24 251 False, then 10.0.16.0/20 4091 True. AWS reserves five addresses per subnet.

**Where does the path break?**

```python
checks = [("dns", True), ("route", True), ("sg outbound", True), ("sg inbound from source group", False), ("listener", True), ("tls/auth", True)]
print(next(name for name, ok in checks if not ok))
```

**Output:** sg inbound from source group

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Network | VPC | VPC |
| Resource filtering | Security groups | Firewall rules |
| Private services | PrivateLink | Private Service Connect |
| NAT | NAT Gateway | Cloud NAT |

## Examples

**Python: find overlapping ranges**

```python
from ipaddress import ip_network

vpc = ip_network("10.0.0.0/16")
print([str(net) for net in map(ip_network, ["10.0.2.0/24", "10.1.0.0/16"]) if net.overlaps(vpc)])
```

**Output:** ['10.0.2.0/24']

**Python: security group idea**

```python
inbound = {("app-sg", 5432)}

def permitted(source, port):
    return (source, port) in inbound

print(permitted("app-sg", 5432), permitted("internet", 5432))
```

**Output:** True False

**Python: compare invented NAT and endpoint costs**

```python
gb = 1000
nat = 30 + gb * 0.04
interface_endpoint = 15 + gb * 0.01
print(nat, interface_endpoint)
```

**Output:** 70.0 25.0 with invented rates, not price quotes

**AWS CLI: inspect routes and groups**

```text
aws ec2 describe-route-tables --query "RouteTables[].RouteTableId"
aws ec2 describe-security-groups --query "SecurityGroups[].GroupName"
```

## Common Pitfalls

- Opening a database to 0.0.0.0/0
- Sending large S3 traffic through NAT unnecessarily
- Checking only IAM when a route is missing

## Interview Questions

**1. Security group or network ACL?**

Security groups are stateful and attached to resources. Network ACLs are stateless and attached to subnets.

**2. When use a VPC endpoint?**

To reach a supported service through a private path.

**3. How do you diagnose connectivity?**

Check DNS, route, filters, endpoint, TLS, identity and service policy.

## Interview Answers in Depth

**A Glue job cannot connect to RDS. How do you find out why?**

**Strong answer:** I classify the error, then check subnet and route, DNS, the self-referencing group, outbound and inbound rules, NACL, listener, TLS and credentials. A small test from the same subnet and security group separates network from job.

**Trap:** making the database public.

**Gateway or interface endpoint?**

**Strong answer:** Gateway for S3 and DynamoDB, route-based and without charge. Interface for other services or for access from on-premises, with cost per hour, zone and GB. I restrict by endpoint policy.

**How do you reduce data transfer cost?**

**Strong answer:** S3 gateway endpoint, same region and zone, compression, less cross-AZ chatter, no double NAT, and caching. I look at usage types to see which path pays.

**Follow-up: what is the usual largest?** NAT processing and cross-AZ for Kafka or Spark.

## Links

- Networking for Data Engineers
- SSH and Networking Commands
