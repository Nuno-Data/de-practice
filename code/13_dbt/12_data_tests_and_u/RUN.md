# Data Tests and Unit Tests

Run these in order from this folder.

```powershell
dbt run --empty
dbt build
```

```sql
select count(*) from information_schema.tables where table_name = 'inc';
```

Result: 1. The unit test passes without any real version 5 in the data. Starting with dbt build fails: dbt needs the table to exist to learn the columns of this. In CI, create it first with dbt clone or dbt run --empty.

```powershell
dbt build
```

```sql
select sum(net_total) from fct_orders;
```

Result: 50, with the data tests and unit test passing
