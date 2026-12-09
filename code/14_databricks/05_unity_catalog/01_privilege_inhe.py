# Unity Catalog: Privilege inheritance

grants = {("analysts", "prod"): {"USE CATALOG"}, ("analysts", "prod.sales"): {"USE SCHEMA", "SELECT"}, ("interns", "prod.sales.orders"): {"SELECT"}}

def has(group, privilege, obj):
    parts = obj.split(".")
    return any(privilege in grants.get((group, ".".join(parts[:i])), set()) for i in range(1, len(parts) + 1))

def can_read(group, table):
    c, s, _ = table.split(".")
    return has(group, "USE CATALOG", c) and has(group, "USE SCHEMA", f"{c}.{s}") and has(group, "SELECT", table)

print(can_read("analysts", "prod.sales.orders"), can_read("analysts", "prod.sales.table_of_next_year"), can_read("interns", "prod.sales.orders"))

# Output: True True False. Inheritance includes future tables, and SELECT alone is not enough.
