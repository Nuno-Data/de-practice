# Networking for Data Engineers: Python: overlapping ranges block peering

from ipaddress import ip_network

hub = ip_network("10.0.0.0/16")
spokes = ["10.0.128.0/20", "10.1.0.0/16", "10.2.0.0/16"]
print([s for s in spokes if hub.overlaps(ip_network(s))])

# Output: ['10.0.128.0/20']
