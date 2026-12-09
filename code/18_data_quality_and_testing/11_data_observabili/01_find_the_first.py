# Data Observability: Find the first failing upstream

upstream = {"dash.revenue": ["fct.sales"], "fct.sales": ["stg.orders", "dim.store"], "stg.orders": ["raw.orders"], "dim.store": [], "raw.orders": []}
status = {"dash.revenue": "bad", "fct.sales": "bad", "stg.orders": "bad", "raw.orders": "bad", "dim.store": "ok"}

def root(node):
    bad_parents = [p for p in upstream[node] if status[p] == "bad"]
    return root(bad_parents[0]) if bad_parents else node

print(root("dash.revenue"))

# Output: raw.orders. Fix the source of the problem, not the dashboard.
