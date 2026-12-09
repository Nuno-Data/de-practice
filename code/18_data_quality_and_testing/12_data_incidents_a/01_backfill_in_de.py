# Data Incidents and Root Cause Analysis: Backfill in dependency order

deps = {"stg.orders": [], "fct.sales": ["stg.orders"], "agg.daily": ["fct.sales"], "dash.export": ["agg.daily", "fct.sales"]}
done, order = set(), []

def run(node):
    for d in deps[node]:
        if d not in done:
            run(d)
    if node not in done:
        done.add(node)
        order.append(node)

for n in deps:
    run(n)
print(order)

# Output: ['stg.orders', 'fct.sales', 'agg.daily', 'dash.export']
