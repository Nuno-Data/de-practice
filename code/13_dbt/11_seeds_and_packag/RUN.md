# Seeds and Packages

Run these in order from this folder.

```powershell
dbt build
```

```sql
select * from mapped order by code;
select min(code) from codes;
```

Result: 01234 north and 55555 unmapped. The leading zeros survive, so the minimum is 00987.

```powershell
dbt build
```

```sql
select * from customers order by id;
```

Result: Portugal for 1 and null for the unknown code of 2
