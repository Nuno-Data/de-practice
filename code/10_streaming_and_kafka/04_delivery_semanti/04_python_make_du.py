# Delivery Semantics: Python: make duplicates harmless

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE payments (event_id TEXT PRIMARY KEY, amount INTEGER)")
for event in [("e1", 20), ("e1", 20), ("e2", 30)]:
    with db:
        db.execute("INSERT INTO payments VALUES (?, ?) ON CONFLICT DO NOTHING", event)
print(db.execute("SELECT SUM(amount) FROM payments").fetchone()[0])
db.close()

# Output: 50
