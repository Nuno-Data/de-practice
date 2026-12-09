# Governance: Knowledge Catalog (formerly Dataplex): Python: downstream impact

edges = {"raw": ["staging"], "staging": ["orders"], "orders": ["dashboard", "finance"]}
queue, impact = ["raw"], []
while queue:
    for child in edges.get(queue.pop(0), []):
        impact.append(child)
        queue.append(child)
print(impact)

# Output: ['staging', 'orders', 'dashboard', 'finance']
