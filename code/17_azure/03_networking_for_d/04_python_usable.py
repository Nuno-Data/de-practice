# Networking for Data Engineers: Python: usable addresses in a subnet

from ipaddress import ip_network

for size in (26, 24):
    print(size, ip_network(f"10.0.0.0/{size}").num_addresses - 5)

# Output: 26 59, 24 251. Azure keeps five addresses in each subnet.
