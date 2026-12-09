# Project 2: Dimensional Model with dbt

Run these in order from this folder.

```powershell
dbt build
```

```sql
select order_date, country, orders, revenue from rpt_daily_revenue order by order_date, country
```

Result: dbt build passes every model, seed and test. The report shows 2026-12-01 DE 1 order 80.00, 2026-12-01 PT 1 order 120.50, and 2026-12-02 PT 1 order 60.00. The cancelled order is excluded, and the upper-case "PAID" status is counted because staging lower-cases it; without that, the accepted_values test would fail.
