# Networking for Data Engineers: Python: compare invented NAT and endpoint costs

gb = 1000
nat = 30 + gb * 0.04
interface_endpoint = 15 + gb * 0.01
print(nat, interface_endpoint)

# Output: 70.0 25.0 with invented rates, not price quotes
