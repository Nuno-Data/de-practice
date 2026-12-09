# Networking for Data Engineers: Python: find overlapping ranges

from ipaddress import ip_network

vpc = ip_network("10.0.0.0/16")
print([str(net) for net in map(ip_network, ["10.0.2.0/24", "10.1.0.0/16"]) if net.overlaps(vpc)])

# Output: ['10.0.2.0/24']
