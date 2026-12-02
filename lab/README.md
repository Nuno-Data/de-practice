# Local lab database

A small DuckDB retail database to explore, query and break. `lab.duckdb` is not stored in Git.

```powershell
python lab/build_lab.py
python lab/query.py "SELECT status, COUNT(*) FROM raw.orders GROUP BY status"
```

| Schema | Use |
|---|---|
| `raw` | Source data with deliberate problems. Treat it as read-only |
| `staging`, `marts` | Build your models here |
| `sandbox` | Try anything |

Run `build_lab.py` again to reset **all four schemas**, including your own tables in them.

## Try these
1. Find the duplicate orders.
2. Find orders whose customer does not exist.
3. Clean the city names.
4. Find the line with an invalid price.
5. Find orders that were loaded more than one day late.
6. Build a daily revenue table that counts only paid orders, then prove its total.
