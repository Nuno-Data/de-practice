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

## Links

- Networking for Data Engineers
- SSH and Networking Commands
