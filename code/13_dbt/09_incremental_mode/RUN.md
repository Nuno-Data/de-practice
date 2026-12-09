# Incremental Models

Run these in order from this folder.

```powershell
dbt build --vars "{run: 1}"
dbt build --vars "{run: 2, lookback: 0}"
```

```sql
select count(*) as without_lookback from late_fact;
```

```powershell
dbt build --vars "{run: 2, lookback: 3}"
dbt build --vars "{run: 2, lookback: 3}"
```

```sql
select count(*) as with_lookback, count(distinct id) as ids from late_fact;
```

Result: 2 without lookback, then 3 rows and 3 ids with it, also after repeating.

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
