# Project Structure: Staging, Intermediate, Marts

Run these in order from this folder.

```powershell
dbt build
```

```sql
select city, round(amount_eur, 2) from fct_orders order by order_id;
```

Result: porto 50.0 and lisbon 25.5. The mart knows nothing about CITY_NAME or cents.

```powershell
dbt build
```

```sql
select * from fct_city_revenue order by city;
```

Result: lisbon 20.00, porto 50.00
