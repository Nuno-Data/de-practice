# CDC Pipelines: Python: apply changes and checkpoint together

import sqlite3

events = [(1, "I", 1, "Porto"), (2, "U", 1, "Lisbon"), (2, "U", 1, "Lisbon"), (3, "I", 2, "Faro"), (4, "D", 1, None)]
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT)")
db.execute("CREATE TABLE state (position INTEGER)")
db.execute("INSERT INTO state VALUES (0)")
for position, operation, key, city in events:
    with db:
        if position <= db.execute("SELECT position FROM state").fetchone()[0]:
            continue
        if operation == "D":
            db.execute("DELETE FROM customers WHERE id = ?", (key,))
        else:
            db.execute("INSERT INTO customers VALUES (?, ?) ON CONFLICT (id) DO UPDATE SET city = excluded.city", (key, city))
        db.execute("UPDATE state SET position = ?", (position,))
print(db.execute("SELECT * FROM customers").fetchall(), db.execute("SELECT position FROM state").fetchone()[0])
db.close()

# Output: [(2, 'Faro')] 4
