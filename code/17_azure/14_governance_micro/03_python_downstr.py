# Governance: Microsoft Purview: Python: downstream impact from lineage

edges = {"raw.orders": ["silver.orders"], "silver.orders": ["gold.sales", "ml.features"], "gold.sales": ["report.daily"]}

def downstream(node):
    out = set()
    for child in edges.get(node, []):
        out |= {child} | downstream(child)
    return out

print(sorted(downstream("silver.orders")))

# Output: ['gold.sales', 'ml.features', 'report.daily']
