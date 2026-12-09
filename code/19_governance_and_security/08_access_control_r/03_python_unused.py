# Access Control: RBAC and ABAC: Python: unused grants to remove

grants = {"ana": {"sales", "hr"}, "rui": {"orders"}}
used_90_days = {"ana": {"sales"}, "rui": {"orders"}}
print({u: sorted(g - used_90_days.get(u, set())) for u, g in grants.items() if g - used_90_days.get(u, set())})

# Output: {'ana': ['hr']}
