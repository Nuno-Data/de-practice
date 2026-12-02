import numpy as np
import pandas as pd
import pytest

from learn_data_eng import exercises_pandas as ex


@pytest.fixture
def raw_orders():
    return pd.DataFrame({
        "order_id":   [1, 2, 3, 4, 4, 5],
        "customer":   ["alice", "bob", " ALICE", "carol", "carol", "zed"],
        "product":    ["keyboard", "mouse", "monitor", "mouse", "mouse", "cable"],
        "qty":        [1, 2, 1, np.nan, np.nan, 3],
        "unit_price": [50.0, 20.0, 200.0, 20.0, 20.0, 5.0],
    })


@pytest.fixture
def orders(raw_orders):
    return ex.add_revenue(ex.clean_orders(raw_orders))


def test_clean_orders(raw_orders):
    df = ex.clean_orders(raw_orders)
    assert len(df) == 5
    assert df["customer"].tolist() == ["alice", "bob", "alice", "carol", "zed"]
    assert df["qty"].tolist() == [1, 2, 1, 1, 3]
    assert pd.api.types.is_integer_dtype(df["qty"])
    assert df.index.tolist() == [0, 1, 2, 3, 4]
    assert len(raw_orders) == 6, "don't modify the input DataFrame"


def test_add_revenue(orders):
    assert orders["revenue"].tolist() == [50.0, 40.0, 200.0, 20.0, 15.0]


def test_top_customers(orders):
    assert ex.top_customers(orders, 2) == ["alice", "bob"]


def test_revenue_by_product(orders):
    result = ex.revenue_by_product(orders)
    assert list(result.columns) == ["product", "orders", "revenue"]
    assert result["product"].tolist() == ["monitor", "mouse", "keyboard", "cable"]
    assert result["orders"].tolist() == [1, 2, 1, 1]
    assert result["revenue"].tolist() == [200.0, 60.0, 50.0, 15.0]
    assert result.index.tolist() == [0, 1, 2, 3]


def test_orders_with_country(orders):
    customers = pd.DataFrame({"customer": ["alice", "bob", "carol"], "country": ["PT", "ES", "PT"]})
    result = ex.orders_with_country(orders, customers)
    assert len(result) == len(orders)
    assert result["country"].tolist() == ["PT", "ES", "PT", "PT", "UNKNOWN"]
