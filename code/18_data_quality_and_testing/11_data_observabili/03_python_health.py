# Data Observability: Python: health summary

tables = {"fct.sales": {"fresh": True, "volume": True, "schema": False}, "dim.customer": {"fresh": True, "volume": True, "schema": True}}
print({t: "unhealthy" if not all(c.values()) else "ok" for t, c in tables.items()})

# Output: {'fct.sales': 'unhealthy', 'dim.customer': 'ok'}
