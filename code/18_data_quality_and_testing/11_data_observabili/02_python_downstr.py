# Data Observability: Python: downstream impact from lineage

lineage = {"raw.orders": ["stg.orders"], "stg.orders": ["fct.sales"], "fct.sales": ["dash.revenue", "ml.forecast"]}

def impacted(node):
    out = []
    for child in lineage.get(node, []):
        out += [child] + impacted(child)
    return out

print(impacted("raw.orders"))

# Output: ['stg.orders', 'fct.sales', 'dash.revenue', 'ml.forecast']
