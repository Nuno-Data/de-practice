# ref, Lineage and the DAG

Run these in order from this folder.

```powershell
dbt ls --select a1+1
dbt ls --select +c1,tag:finance
dbt build --select +c1
```

```sql
select count(*) from c1;
```

Result: 1 row. The first selection lists a1, b1 and b2, and the second b1 and c1.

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
