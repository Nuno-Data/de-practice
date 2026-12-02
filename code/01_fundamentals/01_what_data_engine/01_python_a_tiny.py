# What Data Engineers Do: Python: a tiny extract, transform, load job

import csv, io, sqlite3

raw = io.StringIO("order_id,total\n1,20.00\n2,bad\n3,15.50\n")
good, rejected = [], []

for row in csv.DictReader(raw):
    try:
        good.append((int(row["order_id"]), float(row["total"])))
    except ValueError:
        rejected.append(row)

with sqlite3.connect(":memory:") as db:
    db.execute("CREATE TABLE orders (order_id INTEGER PRIMARY KEY, total REAL)")
    db.executemany("INSERT INTO orders VALUES (?, ?)", good)
    print(db.execute("SELECT COUNT(*), SUM(total) FROM orders").fetchone())
print(len(rejected), "rejected")

# Output: (2, 35.5) and 1 rejected
