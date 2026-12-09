# Models and Materializations

Run these in order from this folder.

```powershell
dbt build
```

```sql
select table_name, table_type from information_schema.tables order by table_name;
```

Result: base_v is a VIEW and total_t is a BASE TABLE. A different type in the contract would stop the build.

```powershell
dbt build
```

```sql
select table_name, table_type from information_schema.tables order by table_name;
select * from table_model;
```

Result: table_model is a table and view_model is a view. There is no ephemeral object. The value is 40.
