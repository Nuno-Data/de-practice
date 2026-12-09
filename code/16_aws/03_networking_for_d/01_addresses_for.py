# Networking for Data Engineers: Addresses for a big job

import ipaddress as ip

for cidr in ("10.0.1.0/24", "10.0.16.0/20"):
    usable = ip.ip_network(cidr).num_addresses - 5
    print(cidr, usable, usable >= 300)

# Output: 10.0.1.0/24 251 False, then 10.0.16.0/20 4091 True. AWS reserves five addresses per subnet.
