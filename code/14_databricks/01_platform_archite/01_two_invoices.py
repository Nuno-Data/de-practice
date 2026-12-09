# Platform Architecture: Two invoices

def hourly(nodes, dbu_per_node, dbu_price, vm_price):
    databricks = nodes * dbu_per_node * dbu_price
    cloud = nodes * vm_price
    return round(databricks, 2), round(cloud, 2), round(databricks + cloud, 2)

print(hourly(5, 2, 0.15, 0.40), hourly(5, 2, 0.55, 0.40))

# Output: (1.5, 2.0, 3.5) (5.5, 2.0, 7.5). The same machines as job compute and as all-purpose compute, with illustrative prices.
