# SSH and Networking Commands: Parsing an SSH config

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

# Output: bastion 5433 10.0.2.15:5432. ssh db-tunnel then opens the tunnel through the bastion with one short command.
