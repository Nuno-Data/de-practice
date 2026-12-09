# Project Setup and Profiles

Run these in order from this folder.

```powershell
dbt debug
dbt build
```

```sql
select count(*), max(day) from recent;
```

Result: 3 rows and 2026-01-03. Another target name would keep all 10 rows.

```powershell
dbt debug
dbt build
```

```sql
select * from setup_check;
```

Result: dev, duckdb
