# Jinja and Macros

Run these in order from this folder.

```powershell
dbt build --vars "row_limit: 5"
```

```sql
select * from customer_flags;
select count(*) from limited;
```

Result: porto, 2, 1. The limited model has 5 rows.
