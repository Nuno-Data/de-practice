# Documentation and Exposures

Run these in order from this folder.

```powershell
dbt build
dbt docs generate
dbt ls --resource-type exposure
```

```sql
select * from daily_sales;
```

Result: one documented row, and dbt lists the sales_dashboard exposure.
