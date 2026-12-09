# CI-CD for Data Pipelines and Schema Changes: Python: which models slim CI builds

children = {"stg_orders": ["int_orders"], "int_orders": ["fct_sales", "fct_returns"], "fct_sales": ["mart_kpi"], "fct_returns": [], "mart_kpi": [], "dim_store": ["fct_sales"]}

def downstream(m):
    return [m] + [x for c in children[m] for x in downstream(c)]

print(sorted(set(downstream("int_orders"))))

# Output: ['fct_returns', 'fct_sales', 'int_orders', 'mart_kpi']. Like dbt build --select state:modified+.
