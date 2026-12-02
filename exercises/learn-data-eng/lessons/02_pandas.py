"""
Lesson 2: pandas, tables in Python.

Run it:  uv run python lessons/02_pandas.py

Big idea: a DataFrame is a table with named columns. Each column is
basically a NumPy array, so everything from lesson 1 still applies.
"""
import io
import pandas as pd

def section(title):
    print(f"\n=== {title} ===")

# A messy CSV, like the ones you'll meet at work. Usually you'd call
# pd.read_csv("file.csv"); here the text is inline so the lesson is self-contained.
RAW_CSV = """order_id,date,customer,product,qty,unit_price
1,2026-01-03,alice,keyboard,1,49.90
2,2026-01-03,bob,mouse,2,19.90
3,2026-01-04,ALICE ,monitor,1,199.00
4,2026-01-05,carol,mouse,,19.90
5,2026-01-05,bob,keyboard,1,49.90
5,2026-01-05,bob,keyboard,1,49.90
6,2026-02-10,dave,monitor,2,199.00
7,2026-02-11,carol,cable,5,4.50
"""

# ---------------------------------------------------------------------------
section("1. Load & inspect")
df = pd.read_csv(io.StringIO(RAW_CSV), parse_dates=["date"])
print(df)
print("\nColumn types:\n", df.dtypes)
print("\nMissing values per column:\n", df.isna().sum())

# ---------------------------------------------------------------------------
section("2. Clean: the unglamorous 80% of data work")
df = df.drop_duplicates()                                        # order 5 appeared twice
df["customer"] = df["customer"].str.strip().str.lower()          # "ALICE " -> "alice"
df["qty"] = df["qty"].fillna(1).astype(int)                      # assume a missing qty means 1
print(df)

# ---------------------------------------------------------------------------
section("3. New columns (vectorized, like NumPy)")
df["revenue"] = df["qty"] * df["unit_price"]
df["month"] = df["date"].dt.to_period("M").astype(str)
print(df[["order_id", "customer", "revenue", "month"]])

# ---------------------------------------------------------------------------
section("4. Filter rows")
big = df[df["revenue"] > 50]
print(big[["order_id", "customer", "revenue"]])
# Combine conditions with & (and) and | (or), and wrap each one in ():
print(df[(df["product"] == "mouse") | (df["qty"] >= 5)][["order_id", "product", "qty"]])

# ---------------------------------------------------------------------------
section("5. groupby: the SQL GROUP BY of pandas")
per_customer = (
    df.groupby("customer")
      .agg(orders=("order_id", "count"), revenue=("revenue", "sum"))
      .sort_values("revenue", ascending=False)
)
print(per_customer)

per_month = df.groupby("month")["revenue"].sum()
print("\nRevenue per month:\n", per_month)

# ---------------------------------------------------------------------------
section("6. Join two tables (merge)")
customers = pd.DataFrame({
    "customer": ["alice", "bob", "carol", "dave"],
    "country":  ["PT", "ES", "PT", "FR"],
})
joined = df.merge(customers, on="customer", how="left")
print(joined.groupby("country")["revenue"].sum())

# ---------------------------------------------------------------------------
section("7. Save")
# Parquet is the standard data-engineering format (typed, compressed, fast).
# It needs `uv add pyarrow`. For now we write CSV to memory:
out = io.StringIO()
per_customer.to_csv(out)
print(out.getvalue())

print("Done! Next: src/learn_data_eng/exercises_pandas.py")
