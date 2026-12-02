"""
pandas exercises. Replace each `raise NotImplementedError` with your solution.

Check your work:  uv run pytest tests/test_pandas.py -v

Every function receives a DataFrame of orders with these columns:
    order_id (int), customer (str), product (str), qty (int or NaN), unit_price (float)
"""
import pandas as pd


def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy:
      - drop exact duplicate rows
      - customer names: strip whitespace and lowercase them
      - missing qty -> 1, and qty becomes int
      - reset the index (0, 1, 2, ...) at the end
    """
    raise NotImplementedError


def add_revenue(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with a new column `revenue` = qty * unit_price."""
    raise NotImplementedError


def top_customers(df: pd.DataFrame, n: int) -> list[str]:
    """Return the names of the n customers with the highest total revenue,
    highest first. Assume df already has a `revenue` column.
    Hint: groupby -> sum -> nlargest -> .index.tolist()"""
    raise NotImplementedError


def revenue_by_product(df: pd.DataFrame) -> pd.DataFrame:
    """Return a DataFrame with columns [product, orders, revenue]:
    one row per product, sorted by revenue descending, with a plain 0..n index.
    Hint: groupby(..., as_index=False).agg(orders=("order_id", "count"), ...)"""
    raise NotImplementedError


def orders_with_country(orders: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    """Left-join `customers` (columns: customer, country) onto orders.
    Orders whose customer is unknown get country "UNKNOWN"."""
    raise NotImplementedError
