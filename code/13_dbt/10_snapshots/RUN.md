# Snapshots

Run these in order from this folder.

```powershell
dbt build --vars "version: 1"
dbt build --vars "version: 2"
```

```sql
select city, cast(dbt_valid_from as date), cast(dbt_valid_to as date) from customer_history order by dbt_valid_from;
```

Result: Porto is valid from January 1 to March 1. Lisbon starts March 1 and is current.
