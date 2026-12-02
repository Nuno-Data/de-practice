# Seeds and Packages

Run these in order from this folder.

```powershell
dbt build
```

```sql
select * from customers order by id;
```

Result: Portugal for 1 and null for the unknown code of 2
