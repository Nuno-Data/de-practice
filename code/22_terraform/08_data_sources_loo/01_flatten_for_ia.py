# Data Sources, Loops and Conditionals: flatten for IAM bindings per dataset and group

access = {"raw": ["engineers"], "marts": ["analysts", "engineers"]}
bindings = [{"dataset": d, "group": g} for d, groups in access.items() for g in groups]
as_map = {f"{b['dataset']}/{b['group']}": b for b in bindings}
print(sorted(as_map))

# Output: ['marts/analysts', 'marts/engineers', 'raw/engineers']. Composite keys give each binding a stable address for for_each.
