# Networking for Data Engineers: Do networks overlap, and is the subnet large enough?

import ipaddress as ip

a, b = ip.ip_network("10.0.0.0/16"), ip.ip_network("10.0.128.0/20")
subnet = ip.ip_network("10.1.0.0/28")
print(a.overlaps(b), subnet.num_addresses - 4, subnet.num_addresses - 4 >= 40)

# Output: True 12 False. Google reserves four addresses in each primary subnet range.
