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

## Links

- Encryption and Key Management
- SSH and Networking Commands
