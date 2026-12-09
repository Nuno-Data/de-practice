# Azure Databricks: Python: two-part cost

nodes, hours = 5, 3
dbu_per_node, price_dbu, price_vm = 1.5, 0.30, 0.40
dbu = nodes * hours * dbu_per_node * price_dbu
vm = nodes * hours * price_vm
print(dbu, vm, dbu + vm)

# Output: 6.75 6.0 12.75 with invented prices
