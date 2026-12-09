# SSH and Networking Commands

## Summary

SSH gives **encrypted remote shells, file copies and tunnels** using key pairs. Networking commands answer the most common pipeline question: **can this machine reach that service**, and if not, is it DNS, routing, a firewall or the service itself?

## Key Concepts

| Command | Use |
|---|---|
| ssh user@host | Remote shell |
| ssh-keygen -t ed25519 | Create a key pair |
| scp, rsync -avz | Copy files, rsync copies only differences |
| ssh -L 5433:db.internal:5432 bastion | Local port forwarding through a bastion |
| ssh -J bastion host | Jump through a bastion |
| ~/.ssh/config | Host aliases, users, keys, jump hosts |
| curl -v, curl -I | HTTP requests and headers |
| dig, nslookup | DNS lookup |
| nc -zv host port | Is a TCP port open |
| ss -tlnp | Listening ports on this machine |
| ip addr, ip route | Interfaces and routes |
| traceroute, mtr | Path to a host |

**Troubleshooting order**

- DNS: does the name resolve to the expected address
- Route and firewall: does a TCP connection open (nc)
- TLS: is the certificate valid (curl -v, openssl s_client)
- Application: authentication, permissions, response

## Deep Dive

**How SSH authentication works**

The client and server agree on encryption, then the server proves its identity with its host key, which the client checks against known_hosts (a changed host key warning can mean a rebuilt server or an attack). The user then authenticates, normally with a key pair: the server has the public key in ~/.ssh/authorized_keys, and the client proves possession of the private key without sending it. Use ed25519 keys with a passphrase, an agent (ssh-agent) to avoid retyping, and never copy private keys between machines; create a key per device.

**Centralized access in the cloud**

Managing authorized_keys files on many servers does not scale and is hard to revoke. Cloud alternatives tie access to IAM: AWS Systems Manager Session Manager (no open ports, sessions logged), EC2 Instance Connect (temporary keys), GCP OS Login (keys bound to identities) and IAP TCP forwarding. SSH certificates signed by a CA (with short validity) are another approach. In interviews, preferring these over shared keys shows security awareness.

**Tunnels**

Local forwarding (-L 5433:db.internal:5432 via a bastion) makes a private database reachable on localhost:5433. Remote forwarding (-R) exposes a local port on the remote side. Dynamic forwarding (-D) creates a SOCKS proxy. ProxyJump (-J) chains through bastions. These are standard ways to reach private databases from a laptop, but cloud proxies (Cloud SQL Auth Proxy, Session Manager port forwarding) give the same with IAM and audit logs.

**Copying data**

scp is simple; rsync -avz --partial --progress resumes interrupted transfers, copies only differences and can delete extra files (--delete, carefully). For large data to the cloud, use cloud CLIs (aws s3 sync, gcloud storage rsync) or transfer services rather than copying through a VM.

**Networking layers for troubleshooting**

Most "cannot connect" problems fall into layers. Name resolution: dig +short host shows addresses; private DNS zones mean names resolve differently inside and outside a network. Routing and firewalls: nc -zv host port tests TCP; a timeout usually means a firewall or routing drop, "connection refused" means the host answered but nothing listens on that port. TLS: curl -v or openssl s_client -connect host:443 shows certificates and errors such as expired or wrong host name. Application: HTTP status codes, database authentication errors.

**Inspecting the local machine**

ss -tlnp lists listening TCP ports with processes (netstat is the older tool). ip addr and ip route show interfaces and the default route. /etc/resolv.conf shows DNS servers. curl ifconfig.me style services reveal the public egress address, which matters when a partner must allowlist your IP; in the cloud, a NAT gateway or Cloud NAT gives a fixed egress address.

**HTTP with curl**

curl -sS -f fails on HTTP errors, -H adds headers, -d sends data, --retry retries transient errors, -o saves output, -w "%{http_code}" prints the status. In scripts, never put tokens on the command line where other users can see them in ps; read them from files or environment variables.

**Proxies and certificates in corporate networks**

Corporate proxies and TLS inspection cause many pipeline failures: set HTTPS_PROXY and NO_PROXY, and add the corporate CA to the trust store (or REQUESTS_CA_BUNDLE for Python) rather than disabling verification.

**Refused versus timeout**

```python
import socket

s = socket.socket()
s.bind(("127.0.0.1", 0))
port = s.getsockname()[1]
s.close()

try:
    socket.create_connection(("127.0.0.1", port), timeout=5)
except ConnectionRefusedError:
    print("refused: host reachable, nothing listening")
except socket.timeout:
    print("timeout: likely firewall or routing")
```

**Output:** refused: host reachable, nothing listening. A refusal points to the service, a timeout to the network path.

**Parsing an SSH config**

```python
config = """Host bastion
  HostName bastion.example.com
  User etl
Host db-tunnel
  HostName 10.0.2.15
  ProxyJump bastion
  LocalForward 5433 10.0.2.15:5432"""
hosts, cur = {}, None
for line in config.splitlines():
    key, _, value = line.strip().partition(" ")
    if key == "Host":
        cur = hosts.setdefault(value, {})
    else:
        cur[key] = value
print(hosts["db-tunnel"]["ProxyJump"], hosts["db-tunnel"]["LocalForward"])
```

**Output:** bastion 5433 10.0.2.15:5432. ssh db-tunnel then opens the tunnel through the bastion with one short command.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Reach private databases | Session Manager port forwarding, bastion | IAP TCP forwarding, Cloud SQL Auth Proxy |
| Firewall rules | Security groups, network ACLs | VPC firewall rules |
| Connectivity diagnosis | Reachability Analyzer | Connectivity Tests |

## Examples

**~/.ssh/config with a bastion (not run here)**

```text
Host bastion
  HostName bastion.example.com
  User etl
  IdentityFile ~/.ssh/id_ed25519

Host db-tunnel
  HostName 10.0.2.15
  User etl
  ProxyJump bastion
  LocalForward 5433 10.0.2.15:5432
```

**Python: is a port open**

```python
import socket

server = socket.socket()
server.bind(("127.0.0.1", 0))
server.listen()
port = server.getsockname()[1]

def is_open(host, port, timeout=1.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False

print(is_open("127.0.0.1", port))
server.close()
print(is_open("127.0.0.1", port))
```

**Output:** True / False. Like nc -zv: the port answers while the server listens, and refuses after it closes.

**Python: DNS lookup**

```python
import socket

print(socket.gethostbyname("localhost"))
```

**Output:** 127.0.0.1

## Common Pitfalls

- Sharing private keys or keys without a passphrase on laptops
- Opening database ports to the internet instead of using tunnels or private access
- Testing with ping when ICMP is blocked although the port is open
- Disabling host key checking permanently

## Interview Questions

**1. Your job cannot connect to a database. How do you debug?**

Check DNS (dig), then the port (nc -zv), then firewall rules and routes, then TLS and credentials.

**2. How do you reach a database in a private network from your laptop?**

A tunnel through a bastion or a cloud access proxy, never a public database port.

**3. scp or rsync?**

rsync for large or repeated copies, it transfers only changes and can resume.

## Interview Answers in Depth

**Your Airflow task cannot reach a partner's SFTP server. How do you debug?**

**Strong answer:** From the worker itself: dig the host name, nc -zv host 22 to see refused or timeout, check our egress IP is on their allowlist (NAT address), check security groups or firewall rules and proxies, then ssh -v or sftp -v to see key exchange and authentication errors, and verify the host key.

**Follow-up: it works from your laptop but not from the worker. Why?** Different network path: private subnet without NAT, different egress IP, DNS or proxy settings.

**How should engineers access production servers?**

**Strong answer:** Through IAM-based access like Session Manager or OS Login with logging, no shared keys, no open SSH ports to the internet, and break-glass for emergencies.

**Trap:** sharing one private key in a password manager for the whole team.

**Refused versus timeout?**

**Strong answer:** Refused: reached the host, nothing listening. Timeout: packets dropped by a firewall or routing.

## Links

- Networking for Data Engineers
- Networking for Data Engineers
