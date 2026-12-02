# Networking for Data Engineers: Python: check address ranges

from ipaddress import ip_network

print(ip_network("10.0.0.0/20").overlaps(ip_network("10.0.8.0/24")))
print(ip_network("10.0.0.0/20").overlaps(ip_network("10.1.0.0/24")))

# Output: True, then False
