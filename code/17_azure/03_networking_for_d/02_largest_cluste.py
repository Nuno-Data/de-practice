# Networking for Data Engineers: Largest cluster for a subnet

from ipaddress import ip_network

for size in (26, 25, 24):
    print(size, ip_network(f"10.2.0.0/{size}").num_addresses - 5)

# Output: 26 59, 25 123, 24 251 nodes at most, shared by all clusters of the workspace
