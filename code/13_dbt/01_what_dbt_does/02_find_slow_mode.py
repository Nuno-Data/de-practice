# What dbt Does: Find slow models in run_results

import json

run_results = json.loads('{"results": [{"unique_id": "model.shop.fct_orders", "execution_time": 420.5}, {"unique_id": "model.shop.dim_customer", "execution_time": 31.0}, {"unique_id": "model.shop.stg_orders", "execution_time": 2.1}]}')
slow = sorted(run_results["results"], key=lambda r: -r["execution_time"])[:2]
print([(r["unique_id"].split(".")[-1], r["execution_time"]) for r in slow])

# Output: [('fct_orders', 420.5), ('dim_customer', 31.0)]
