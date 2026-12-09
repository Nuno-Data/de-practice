# Project Structure: Staging, Intermediate, Marts: Check a structure rule

models = {"fct_orders": ["source.shop.orders"], "dim_customer": ["stg_shop__customers"], "stg_shop__customers": ["source.shop.customers"]}
bad = [m for m, parents in models.items() if m.startswith(("fct_", "dim_")) and any(p.startswith("source.") for p in parents)]
print(bad)

# Output: ['fct_orders']
