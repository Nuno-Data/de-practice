# Data Lineage: Python: upstream and downstream

edges = [("raw.orders", "stg.orders"), ("raw.customers", "stg.customers"), ("stg.orders", "fct.sales"), ("stg.customers", "fct.sales"), ("fct.sales", "dash.revenue")]

def walk(node, forward):
    nxt = [b if forward else a for a, b in edges if (a if forward else b) == node]
    return sorted(set(nxt + [x for n in nxt for x in walk(n, forward)]))

print(walk("fct.sales", False), walk("stg.orders", True))

# Output: ['raw.customers', 'raw.orders', 'stg.customers', 'stg.orders'] ['dash.revenue', 'fct.sales']
