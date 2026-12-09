# Testing and Linting in CI: SQL: lint-like check for SELECT star in models

import re

models = {"stg_orders.sql": "select id, amount from raw.orders", "fct_sales.sql": "select * from stg_orders"}
print([name for name, sql in models.items() if re.search(r"select\s+\*", sql, re.I)])

# Output: ['fct_sales.sql']
