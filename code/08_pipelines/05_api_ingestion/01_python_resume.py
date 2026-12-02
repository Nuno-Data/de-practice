# API Ingestion: Python: resume pages safely

import sqlite3

pages = {"": ([(1, "Porto"), (2, "Lisbon")], "p2"), "p2": ([(2, "Faro"), (3, "Braga")], None)}
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT)")
db.execute("CREATE TABLE state (name TEXT PRIMARY KEY, cursor TEXT)")

cursor = ""
while cursor is not None:
    rows, next_cursor = pages[cursor]
    with db:
        db.executemany(
            "INSERT INTO customers VALUES (?, ?) ON CONFLICT (id) DO UPDATE SET city = excluded.city", rows
        )
        db.execute(
            "INSERT INTO state VALUES ('customers', ?) ON CONFLICT (name) DO UPDATE SET cursor = excluded.cursor",
            (next_cursor,),
        )
    cursor = next_cursor

print(db.execute("SELECT id, city FROM customers ORDER BY id").fetchall())
db.close()

# Output: [(1, 'Porto'), (2, 'Faro'), (3, 'Braga')]. Data and cursor are committed together.
