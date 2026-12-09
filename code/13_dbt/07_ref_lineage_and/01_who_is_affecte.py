# ref, Lineage and the DAG: Who is affected?

children = {"stg_orders": ["int_orders"], "int_orders": ["fct_orders", "fct_returns"], "fct_orders": ["dash_sales"], "fct_returns": [], "dash_sales": []}

def downstream(node):
    found = []
    for c in children[node]:
        found += [c] + downstream(c)
    return found

print(sorted(set(downstream("stg_orders"))), downstream("fct_returns"))

# Output: ['dash_sales', 'fct_orders', 'fct_returns', 'int_orders'] []
