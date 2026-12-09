# Working with Files: CSV, JSON, Parquet: Write and read CSV

import csv, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "orders.csv"
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["id", "city"])
        writer.writeheader()
        writer.writerow({"id": "001", "city": "Porto"})
    with path.open(newline="", encoding="utf-8") as file:
        print(next(csv.DictReader(file)))

# Output: {'id': '001', 'city': 'Porto'}
