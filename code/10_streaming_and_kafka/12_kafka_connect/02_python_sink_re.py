# Kafka Connect: Python: sink retry and upsert

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT)")
for batch in [[(1, "Porto"), (2, "Lisbon")], [(1, "Porto"), (2, "Lisbon")]]:
    with db:
        db.executemany("INSERT INTO customers VALUES (?, ?) ON CONFLICT (id) DO UPDATE SET city = excluded.city", batch)
print(db.execute("SELECT COUNT(*) FROM customers").fetchone()[0])
db.close()

# Output: 2
