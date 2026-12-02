# Asset Bundles and CI-CD: Pytest: test logic before deployment

def total(rows):
    return sum(row["total"] for row in rows if row["status"] == "paid")

def test_total():
    assert total([{"status": "paid", "total": 20}, {"status": "cancelled", "total": 50}]) == 20

# Result: 1 passed
