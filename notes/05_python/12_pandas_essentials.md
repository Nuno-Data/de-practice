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

## Deep Dive

**Think in columns, not in rows**

A DataFrame is a set of columns that share an index. Vectorized operations work on whole columns in compiled code. A loop over rows goes back to Python for each value, with lookups and object creation, and can be a hundred times slower. When you write iterrows or apply with axis=1, ask which column expression says the same: where, map, merge, groupby or string methods usually exist.

**The index is a join key you did not ask for**

Arithmetic between two Series aligns by index labels, not by position. If the labels differ, you get NaN and perhaps a longer result. After filtering, the index keeps gaps. After concat, labels may repeat, and selecting by label returns several rows. Reset the index when it has no meaning, and be explicit when it does. Many mysterious NaN values are alignment.

**Views, copies and assignment**

df[df.x > 0]["y"] = 1 may modify a temporary object. In pandas 3, copy-on-write makes the rule consistent: a derived object behaves as a copy, so chained assignment never changes the original. Always use df.loc[mask, "y"] = 1. Code that relied on views changes behavior when upgrading.

**Missing values**

NaN is a float, so an integer column with a missing value used to become float, and IDs became 1001.0. Nullable types and Arrow-backed types avoid this. NaN is not equal to itself. groupby drops null keys by default, so totals by group may not add up: use dropna=False. merge matches null keys to each other, unlike SQL, which can create surprising rows. That last difference is an excellent interview detail.

**Types and memory**

Reading without types lets pandas guess. Strings stored as Python objects use a lot of memory. Use string or Arrow types, category for repeated values, and smaller numbers where safe. A 2 GB CSV can need 10 GB as objects. Read only the columns you need.

**Merge with a seatbelt**

Use validate="many_to_one" so that pandas raises if the right key is not unique. Use indicator=True to see which rows matched. Check the row count before and after. Column suffixes show when both sides had the same name, which often means that you forgot a key.

**groupby: agg, transform, apply**

agg returns one row per group. transform returns a value for each original row, like a window function. filter keeps or drops entire groups. apply runs arbitrary Python per group and is the slowest. Prefer named aggregations for clear column names. Sorting of groups is on by default and costs time.

**Dates**

Parse once with a format. Use timezone-aware values and convert deliberately. resample needs a datetime index and creates empty periods, which helps find missing days. Comparing naive and aware datetimes raises an error, which is good.

**Method chaining**

assign, query, pipe and groupby in a chain read as a recipe and avoid half-modified intermediate frames. Use pipe to insert your own functions and checks. Very long chains are hard to debug, so break them at meaningful names.

**Out of memory and out of place**

pandas normally works on one core and in memory. Options are to reduce columns and types, process chunks, push work into SQL or DuckDB, or use Polars or Spark. A professional answer is knowing when to leave pandas, not forcing it.

**Determinism and testing**

sort_values is not stable by default for single keys with the default algorithm, so ties may change order. State kind="stable" or add a tie-breaker. Compare frames with the testing helpers, with explicit dtype and tolerance.

**Three surprises in one example**

```python
import pandas as pd

a, b = pd.Series([1, 2], index=[0, 1]), pd.Series([10, 20], index=[1, 2])
print((a + b).isna().sum())
left = pd.DataFrame({"k": [None, 1.0]})
right = pd.DataFrame({"k": [None, 1.0], "v": ["n", "x"]})
print(left.merge(right, on="k").shape[0])
s = pd.DataFrame({"g": ["x", None], "t": [1, 2]})
print(s.groupby("g")["t"].sum().sum(), s.groupby("g", dropna=False)["t"].sum().sum())
```

**Output:** 2 missing values from alignment, then 2 rows because null keys match, then 1 and 3 because groupby drops null groups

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

## Interview Answers in Depth

**Why is iterrows slow, and what do you use instead?**

**Strong answer:** It creates a Series per row and runs Python for each. I use vectorized expressions, where or select for conditions, map for lookups, merge for joins and groupby for aggregation. If I truly need row logic, itertuples is faster than iterrows.

**Trap:** replacing iterrows by apply(axis=1) and calling it vectorized.

**How do you verify a merge?**

**Strong answer:** validate for the expected cardinality, indicator for unmatched rows, row counts and totals before and after, key types and nulls. I remember that pandas matches null keys with each other, unlike SQL.

**Your pandas job runs out of memory. Options?**

**Strong answer:** Read fewer columns and better types, filter early, process in chunks with combinable aggregates, avoid copies, and then move the heavy part to DuckDB, Polars or a warehouse. More memory is acceptable if it is cheap and the data will not grow.

## Links

- Polars, DuckDB and PyArrow
- Window Functions
