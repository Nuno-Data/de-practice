# Unity Catalog: Python: permission hierarchy (simulation)

grants = {("main", "USE CATALOG"), ("main.sales", "USE SCHEMA"), ("main.sales.orders", "SELECT")}
needed = {("main", "USE CATALOG"), ("main.sales", "USE SCHEMA"), ("main.sales.orders", "SELECT")}
print(needed <= grants, needed <= grants - {("main.sales", "USE SCHEMA")})

# Output: True False
