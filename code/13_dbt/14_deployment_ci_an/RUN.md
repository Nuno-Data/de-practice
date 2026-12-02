# Deployment, CI and Slim CI

Run these in order from this folder.

```powershell
dbt parse
dbt build
dbt ls --select final+
```

```sql
select * from final;
```

Result: 1, 100
