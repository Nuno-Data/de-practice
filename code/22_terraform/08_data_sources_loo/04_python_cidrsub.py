# Data Sources, Loops and Conditionals: Python: cidrsubnet

import ipaddress

def cidrsubnet(prefix, newbits, netnum):
    return str(list(ipaddress.ip_network(prefix).subnets(prefixlen_diff=newbits))[netnum])

print([cidrsubnet("10.20.0.0/16", 8, i) for i in range(3)])

# Output: ['10.20.0.0/24', '10.20.1.0/24', '10.20.2.0/24'], the same as Terraform's cidrsubnet("10.20.0.0/16", 8, i).
