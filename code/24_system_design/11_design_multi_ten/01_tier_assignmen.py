# Design: Multi-Tenant Data Platform: Tier assignment by usage

usage_tb_month = {"acme": 2.5, "globex": 40.0, "initech": 0.3, "umbrella": 12.0}
def tier(tb):
    return "dedicated compute" if tb >= 10 else "shared pool"
print({t: tier(u) for t, u in usage_tb_month.items()})

# Output: {'acme': 'shared pool', 'globex': 'dedicated compute', 'initech': 'shared pool', 'umbrella': 'dedicated compute'}. Heavy tenants move to dedicated compute so they cannot slow the shared pool.
