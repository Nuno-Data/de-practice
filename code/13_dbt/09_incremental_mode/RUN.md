# Incremental Models

Run these in order from this folder.

```powershell
dbt build --vars "through_version: 1"
dbt build --vars "through_version: 2"
dbt build --vars "through_version: 2"
```

```sql
select * from current_orders order by id;
```

Result: 1 Porto, 2 Braga, 3 Lisbon. Repeating the second run adds nothing.

```powershell
dbt build --full-refresh --vars "through_version: 2"
```

```sql
select count(*), sum(version) from current_orders;
```

Result: 3 rows and version sum 5
