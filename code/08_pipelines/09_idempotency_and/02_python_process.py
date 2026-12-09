# Idempotency and Reprocessing: Python: process an event once

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE processed (event_id TEXT PRIMARY KEY)")
db.execute("CREATE TABLE balance (amount INTEGER)")
db.execute("INSERT INTO balance VALUES (0)")

def handle(event_id, amount):
    with db:
        cursor = db.execute("INSERT INTO processed VALUES (?) ON CONFLICT DO NOTHING", (event_id,))
        if cursor.rowcount:
            db.execute("UPDATE balance SET amount = amount + ?", (amount,))

handle("e1", 20)
handle("e1", 20)
print(db.execute("SELECT amount FROM balance").fetchone()[0])
db.close()

# Output: 20
