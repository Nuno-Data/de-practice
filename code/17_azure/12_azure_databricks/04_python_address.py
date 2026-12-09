# Azure Databricks: Python: addresses needed with VNet injection

from ipaddress import ip_network

usable = ip_network("10.1.0.0/25").num_addresses - 5
print(usable, usable >= 100, usable >= 150)

# Output: 123 True False. Each node uses an address in both subnets.
