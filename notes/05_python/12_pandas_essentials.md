# pandas Essentials

## Summary

pandas provides **DataFrames** for analysis and moderate-sized transformations on one machine. Vectorized operations and explicit types are usually better than row-by-row code.

## Key Concepts

| Operation | Method |
|---|---|
| Select and filter | loc, boolean masks |
| Create columns | assign |
| Join | merge |
| Group | groupby and agg |
| Reshape | pivot_table, melt |
| Combine rows | concat |

- Understand the index before aligning data
- Set types when reading
- pandas usually keeps the working data in memory

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Files | S3 with suitable file-system support | Cloud Storage with suitable file-system support |
| Warehouse query | Athena or Redshift clients | BigQuery client and BigQuery DataFrames |
| Notebook | SageMaker Studio | BigQuery Studio |

## Examples

**Read with explicit types**

```python
import io
import pandas as pd

data = io.StringIO("id,date,total\n001,2026-01-01,20.5\n002,2026-01-02,30\n")
df = pd.read_csv(data, dtype={"id": "string"}, parse_dates=["date"])
print(df["id"].tolist(), df["total"].sum())
```

**Output:** ['001', '002'] 50.5

**Filter, derive and aggregate**

```python
import pandas as pd

df = pd.DataFrame({"city": ["Porto", "Porto", "Lisbon"], "total": [50, 30, 20]})
result = (
    df.loc[df["total"] >= 20]
    .assign(with_tax=lambda x: x["total"] * 1.23)
    .groupby("city", as_index=False)
    .agg(orders=("total", "size"), revenue=("total", "sum"))
)
print(result.to_dict("records"))
```

**Output:** Lisbon has 1 order and 20. Porto has 2 orders and 80.

**Validate a join**

```python
import pandas as pd

orders = pd.DataFrame({"id": [10, 11], "customer_id": [1, 99]})
customers = pd.DataFrame({"customer_id": [1], "name": ["Ana"]})
joined = orders.merge(
    customers, on="customer_id", how="left", validate="many_to_one", indicator=True
)
print(joined.loc[joined["_merge"] == "left_only", "id"].tolist())
```

**Output:** [11]

**Keep the latest row**

```python
import pandas as pd

df = pd.DataFrame({
    "id": [1, 1, 2], "version": [1, 2, 1], "city": ["Porto", "Lisbon", "Faro"]
})
latest = df.sort_values("version").drop_duplicates("id", keep="last").sort_values("id")
print(latest[["id", "city"]].to_dict("records"))
```

**Output:** 1 Lisbon, 2 Faro

**Window calculations**

```python
import pandas as pd

df = pd.DataFrame({"city": ["P", "P", "L"], "day": [1, 2, 1], "total": [10, 20, 5]})
df = df.sort_values(["city", "day"])
df["running"] = df.groupby("city")["total"].cumsum()
df["previous"] = df.groupby("city")["total"].shift()
print(df["running"].tolist())
```

**Output:** [5, 10, 30]

**Reshape**

```python
import pandas as pd

wide = pd.DataFrame({"city": ["Porto"], "jan": [10], "feb": [20]})
long = wide.melt(id_vars="city", var_name="month", value_name="total")
print(long.to_dict("records"))
```

**Output:** one row for jan and one for feb

**Process a CSV in chunks**

```python
import io
import pandas as pd

data = io.StringIO("total\n" + "\n".join(str(n) for n in range(10)))
print(sum(chunk["total"].sum() for chunk in pd.read_csv(data, chunksize=4)))
```

**Output:** 45

## Common Pitfalls

- Looping through rows for simple calculations
- Using chained assignment
- Ignoring duplicate join keys
- Assuming missing values behave like ordinary values

## Interview Questions

**1. What is vectorization?**

Applying an operation to arrays or columns through optimized code.

**2. loc or iloc?**

loc selects by label. iloc selects by integer position.

**3. When is pandas not suitable?**

When data exceeds memory or needs distributed or incremental processing.

## Links

- Polars, DuckDB and PyArrow
- Window Functions
