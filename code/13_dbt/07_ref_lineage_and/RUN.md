# ref, Lineage and the DAG

Run these in order from this folder.

```powershell
dbt ls --select +c
dbt build --select +c
dbt build --select b+
dbt build --select tag:reporting
```

```sql
select * from c;
```

Result: 3
