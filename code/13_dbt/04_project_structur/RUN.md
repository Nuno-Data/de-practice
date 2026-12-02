# Project Structure: Staging, Intermediate, Marts

Run these in order from this folder.

```powershell
dbt build
```

```sql
select * from fct_city_revenue order by city;
```

Result: lisbon 20.00, porto 50.00
