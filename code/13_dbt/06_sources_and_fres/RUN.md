# Sources and Freshness

Run these in order from this folder.

```powershell
dbt run-operation create_source
dbt source freshness
dbt build
```

```sql
select * from stg_orders;
```

Result: order 1 with total 50, and the source is fresh.
