# Data Tests and Unit Tests

Run these in order from this folder.

```powershell
dbt build
```

```sql
select sum(net_total) from fct_orders;
```

Result: 50, with the data tests and unit test passing
