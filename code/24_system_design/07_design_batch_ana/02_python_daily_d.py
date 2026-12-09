# Design: Batch Analytics Platform: Python: daily dependency order

from graphlib import TopologicalSorter

dag = {"stg_orders": {"raw_orders"}, "stg_customers": {"raw_customers"}, "fct_orders": {"stg_orders", "stg_customers"}, "dashboard_refresh": {"fct_orders"}, "raw_orders": set(), "raw_customers": set()}
order = list(TopologicalSorter(dag).static_order())
print(order[-2:])

# Output: ['fct_orders', 'dashboard_refresh']
